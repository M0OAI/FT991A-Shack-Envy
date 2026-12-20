#!/usr/bin/env python3
# Copyright (C) 2026 the Shack Envy authors. SPDX-License-Identifier: GPL-3.0-or-later
# Free software under the GNU GPL v3 or later, WITHOUT ANY WARRANTY. See the LICENSE file.
"""Shack Envy helper (FT-991A Control Suite): serves the app on this computer and lets phones on the same Wi-Fi use it as a remote.

Standard-library Python 3 only (nothing to install).

  http://localhost:8991/          the full app, for Chrome/Edge on this computer (it keeps the radio connected)
  http://<this-computer>:8991/setup   phone setup page: install this computer's certificate (LAN, read-only)
  https://<this-computer>:8992/   the phone remote (PIN required)

Safety:
  * The radio is only ever driven by the app on this computer. Phones send requests; the app decides.
  * Phones must enter the PIN shown in the app. Wrong PINs are rate-limited; repeated guessing changes the PIN.
  * The app's link to this helper is accepted only from this computer and only from the app's own address.
  * The certificate authority is created on this computer, stays here (its key never leaves certs/), and is
    limited (name constraints) to private network addresses and local names.
"""
import base64, hashlib, http.server, ipaddress, json, os, secrets, socket, ssl, struct, sys, threading, time, datetime
from urllib.parse import urlparse, parse_qs

HTTP_PORT, HTTPS_PORT = 8991, 8992
ROOT = os.path.dirname(os.path.abspath(__file__))
CERTS = os.path.join(ROOT, 'certs')
VERSION = 'remote-1'

# ---------------------------------------------------------------- tiny DER / X.509 / RSA (no packages needed)
def _len(n):
    if n < 0x80: return bytes([n])
    b = n.to_bytes((n.bit_length() + 7) // 8, 'big'); return bytes([0x80 | len(b)]) + b
def tlv(tag, content): return bytes([tag]) + _len(len(content)) + content
def seq(*xs): return tlv(0x30, b''.join(xs))
def dset(*xs): return tlv(0x31, b''.join(xs))
def integer(n):
    b = n.to_bytes(max(1, (n.bit_length() + 8) // 8), 'big')   # always room for a leading 0 so it stays positive
    while len(b) > 1 and b[0] == 0 and b[1] < 0x80: b = b[1:]
    return tlv(0x02, b)
def oid(s):
    p = [int(x) for x in s.split('.')]; out = bytes([40 * p[0] + p[1]])
    for v in p[2:]:
        enc = [v & 0x7f]; v >>= 7
        while v: enc.append(0x80 | (v & 0x7f)); v >>= 7
        out += bytes(reversed(enc))
    return tlv(0x06, out)
def bitstring(b, unused=0): return tlv(0x03, bytes([unused]) + b)
def octets(b): return tlv(0x04, b)
NULL = b'\x05\x00'
def utf8(s): return tlv(0x0c, s.encode())
def gtime(dt):  # UTCTime until 2049, GeneralizedTime after (RFC 5280)
    return tlv(0x17, dt.strftime('%y%m%d%H%M%SZ').encode()) if dt.year < 2050 else tlv(0x18, dt.strftime('%Y%m%d%H%M%SZ').encode())

SMALL_PRIMES = [p for p in range(3, 2000) if all(p % q for q in range(2, int(p ** .5) + 1))]
def is_probable_prime(n, rounds=40):
    if n < 2: return False
    for p in SMALL_PRIMES:
        if n % p == 0: return n == p
    d, r = n - 1, 0
    while d % 2 == 0: d //= 2; r += 1
    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2; x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else: return False
    return True
def gen_prime(bits):
    while True:
        c = secrets.randbits(bits) | (1 << (bits - 1)) | (1 << (bits - 2)) | 1
        if is_probable_prime(c): return c
def gen_rsa(bits=2048):
    e = 65537
    while True:
        p, q = gen_prime(bits // 2), gen_prime(bits // 2)
        if p == q: continue
        phi = (p - 1) * (q - 1)
        if phi % e == 0: continue
        n = p * q
        if n.bit_length() != bits: continue
        d = pow(e, -1, phi)
        return dict(n=n, e=e, d=d, p=p, q=q)
def key_pem(k):
    der = seq(integer(0), integer(k['n']), integer(k['e']), integer(k['d']), integer(k['p']), integer(k['q']),
              integer(k['d'] % (k['p'] - 1)), integer(k['d'] % (k['q'] - 1)), integer(pow(k['q'], -1, k['p'])))
    return pem('RSA PRIVATE KEY', der)
def key_from_pem(text):
    der = base64.b64decode(''.join(l for l in text.splitlines() if l and not l.startswith('-----')))
    vals, i = [], 0
    def rd(i):
        tag = der[i]; l = der[i + 1]; i += 2
        if l & 0x80: nb = l & 0x7f; l = int.from_bytes(der[i:i + nb], 'big'); i += nb
        return tag, der[i:i + l], i + l
    _, body, _ = rd(0); j = 0; der_body = body
    while j < len(der_body):
        tag = der_body[j]; l = der_body[j + 1]; j += 2
        if l & 0x80: nb = l & 0x7f; l = int.from_bytes(der_body[j:j + nb], 'big'); j += nb
        vals.append(int.from_bytes(der_body[j:j + l], 'big')); j += l
    return dict(n=vals[1], e=vals[2], d=vals[3], p=vals[4], q=vals[5])
def pem(label, der):
    b = base64.b64encode(der).decode()
    return f'-----BEGIN {label}-----\n' + '\n'.join(b[i:i + 64] for i in range(0, len(b), 64)) + f'\n-----END {label}-----\n'
def spki(k): return seq(seq(oid('1.2.840.113549.1.1.1'), NULL), bitstring(seq(integer(k['n']), integer(k['e']))))
def sign(k, data):
    digest_info = bytes.fromhex('3031300d060960864801650304020105000420') + hashlib.sha256(data).digest()
    klen = (k['n'].bit_length() + 7) // 8
    em = b'\x00\x01' + b'\xff' * (klen - len(digest_info) - 3) + b'\x00' + digest_info
    return pow(int.from_bytes(em, 'big'), k['d'], k['n']).to_bytes(klen, 'big')
def name(cn): return seq(dset(seq(oid('2.5.4.3'), utf8(cn))), dset(seq(oid('2.5.4.10'), utf8('Shack Envy'))))
def ext(o, value, critical=False): return seq(oid(o), b'\x01\x01\xff' if critical else b'', octets(value))
def keyid(k): return hashlib.sha1(seq(integer(k['n']), integer(k['e']))).digest()
SHA256RSA = seq(oid('1.2.840.113549.1.1.11'), NULL)
def make_cert(subject_cn, subject_key, issuer_cn, issuer_key, days, exts):
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0) - datetime.timedelta(minutes=5)
    tbs = seq(tlv(0xa0, integer(2)), integer(secrets.randbits(63) | 1), SHA256RSA, name(issuer_cn),
              seq(gtime(now), gtime(now + datetime.timedelta(days=days))), name(subject_cn), spki(subject_key),
              tlv(0xa3, seq(*exts)))
    return seq(tbs, SHA256RSA, bitstring(sign(issuer_key, tbs)))

PRIVATE_NETS = ['10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16', '127.0.0.0/8', '169.254.0.0/16', '100.64.0.0/10']
def local_names():
    host = socket.gethostname().split('.')[0]
    names = {host, host + '.local', 'localhost'}
    ips = {'127.0.0.1'}
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(('192.0.2.1', 9)); ips.add(s.getsockname()[0]); s.close()   # no packet is sent
    except OSError: pass
    try:
        for *_, sa in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET): ips.add(sa[0])
    except OSError: pass
    ips = {i for i in ips if any(ipaddress.ip_address(i) in ipaddress.ip_network(n) for n in PRIVATE_NETS)}
    extra = [x.strip() for x in os.environ.get('DECK_EXTRA_HOSTS', '').split(',') if x.strip()]
    for x in extra:
        try: ipaddress.ip_address(x); ips.add(x)
        except ValueError: names.add(x)
    return sorted(names), sorted(ips, key=lambda x: tuple(int(p) for p in x.split('.')))

def ensure_certs(log=print):
    os.makedirs(CERTS, exist_ok=True)
    try: os.chmod(CERTS, 0o700)
    except OSError: pass
    ca_key_p, ca_crt_p = os.path.join(CERTS, 'deck-ca.key'), os.path.join(CERTS, 'deck-ca.crt')
    srv_key_p, srv_crt_p, meta_p = os.path.join(CERTS, 'server.key'), os.path.join(CERTS, 'server.crt'), os.path.join(CERTS, 'server.json')
    host = socket.gethostname().split('.')[0]
    if not (os.path.exists(ca_key_p) and os.path.exists(ca_crt_p)):
        log('Creating this computer\'s own certificate authority (one-off, a few seconds)...')
        ca = gen_rsa(2048)
        # limited to private addresses and local names, so it can't vouch for real websites
        permitted = [seq(tlv(0x87, ipaddress.ip_network(n).network_address.packed + ipaddress.ip_network(n).netmask.packed)) for n in PRIVATE_NETS]
        permitted += [seq(tlv(0x82, d.encode())) for d in ('local', 'localhost', host)]
        exts = [ext('2.5.29.19', seq(b'\x01\x01\xff', integer(0)), True), ext('2.5.29.15', bitstring(b'\x06', 1), True),
                ext('2.5.29.14', octets(keyid(ca))), ext('2.5.29.30', seq(tlv(0xa0, b''.join(permitted))))]
        crt = make_cert(f'Shack Envy Local CA ({host})', ca, f'Shack Envy Local CA ({host})', ca, 3650, exts)
        with open(ca_key_p, 'w') as f: f.write(key_pem(ca))
        try: os.chmod(ca_key_p, 0o600)
        except OSError: pass
        with open(ca_crt_p, 'w') as f: f.write(pem('CERTIFICATE', crt))
        for p in (srv_crt_p, meta_p):
            if os.path.exists(p): os.remove(p)
    names, ips = local_names()
    want = {'names': names, 'ips': ips}
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    fresh = meta.get('names') == names and meta.get('ips') == ips and meta.get('until', 0) - time.time() > 30 * 86400
    if not (fresh and os.path.exists(srv_crt_p) and os.path.exists(srv_key_p)):
        ca = key_from_pem(open(ca_key_p).read())
        if os.path.exists(srv_key_p): sk = key_from_pem(open(srv_key_p).read())
        else:
            log('Creating the secure-connection key for phones...'); sk = gen_rsa(2048)
            with open(srv_key_p, 'w') as f: f.write(key_pem(sk))
            try: os.chmod(srv_key_p, 0o600)
            except OSError: pass
        san = [tlv(0x82, n.encode()) for n in names] + [tlv(0x87, ipaddress.ip_address(i).packed) for i in ips]
        exts = [ext('2.5.29.19', seq(), True), ext('2.5.29.15', bitstring(b'\xa0', 5), True), ext('2.5.29.37', seq(oid('1.3.6.1.5.5.7.3.1'))),
                ext('2.5.29.17', seq(*san)), ext('2.5.29.14', octets(keyid(sk))), ext('2.5.29.35', seq(tlv(0x80, keyid(ca))))]
        crt = make_cert(names[0] if names else 'localhost', sk, f'Shack Envy Local CA ({host})', ca, 397, exts)   # Apple: at most 398 days
        with open(srv_crt_p, 'w') as f: f.write(pem('CERTIFICATE', crt) + open(ca_crt_p).read())
        json.dump(dict(want, until=time.time() + 397 * 86400), open(meta_p, 'w'))
    ca_der = base64.b64decode(''.join(l for l in open(ca_crt_p).read().splitlines() if l and not l.startswith('-----')))
    fp = hashlib.sha256(ca_der).hexdigest().upper()
    return dict(ca_crt=ca_crt_p, crt=srv_crt_p, key=srv_key_p, ips=ips, names=names, fingerprint=':'.join(fp[i:i + 2] for i in range(0, 16, 2)) + '…')

# ---------------------------------------------------------------- minimal WebSocket (RFC 6455)
class WS:
    def __init__(self, sock): self.sock, self.lock, self.open = sock, threading.Lock(), True
    def send(self, obj):
        data = (obj if isinstance(obj, str) else json.dumps(obj, separators=(',', ':'))).encode()
        hdr = bytes([0x81]) + (bytes([len(data)]) if len(data) < 126 else bytes([126]) + struct.pack('>H', len(data)) if len(data) < 65536 else bytes([127]) + struct.pack('>Q', len(data)))
        with self.lock:
            try: self.sock.sendall(hdr + data)
            except OSError: self.open = False
    def _read(self, n):
        b = b''
        while len(b) < n:
            c = self.sock.recv(n - len(b))
            if not c: raise ConnectionError
            b += c
        return b
    def recv(self):  # returns text or None when closed
        msg = b''
        while True:
            b0, b1 = self._read(2); op, fin, ln = b0 & 0x0f, b0 & 0x80, b1 & 0x7f
            if ln == 126: ln = struct.unpack('>H', self._read(2))[0]
            elif ln == 127: ln = struct.unpack('>Q', self._read(8))[0]
            if ln > 1 << 20: raise ConnectionError   # nothing legitimate is this big
            mask = self._read(4) if b1 & 0x80 else b'\0\0\0\0'
            data = bytes(x ^ mask[i % 4] for i, x in enumerate(self._read(ln)))
            if op == 8: self.close(); return None
            if op == 9:
                with self.lock: self.sock.sendall(bytes([0x8a, len(data)]) + data); continue
            if op == 10: continue
            msg += data
            if fin: return msg.decode('utf-8', 'replace')
    def close(self):
        if not self.open: return
        self.open = False
        try:
            with self.lock: self.sock.sendall(b'\x88\x00')
        except OSError: pass

# ---------------------------------------------------------------- relay state
class Hub:
    def __init__(self, info):
        self.info, self.lock = info, threading.Lock()
        self.host = None; self.remotes = {}; self.tokens = {}; self.fails = {}; self.total_fails = 0
        self.pin = self.new_pin()
    @staticmethod
    def new_pin(): return f'{secrets.randbelow(10 ** 6):06d}'
    def urls(self):
        local = [n for n in self.info['names'] if n.endswith('.local')]
        return [f'https://{ip}:{HTTPS_PORT}/' for ip in self.info['ips'] if not ip.startswith('127.')] + [f'https://{n}:{HTTPS_PORT}/' for n in local]
    def to_host(self, obj):
        h = self.host
        if h: h.send(obj)
    def hello(self):
        return {'t': 'hello', 'pin': self.pin, 'urls': self.urls(), 'setup': [f'http://{ip}:{HTTP_PORT}/setup' for ip in self.info['ips'] if not ip.startswith('127.')],
                'fingerprint': self.info['fingerprint'], 'ver': VERSION, 'remotes': [dict(id=k, **{x: v[x] for x in ('name', 'ip')}) for k, v in self.remotes.items()]}
    def rotate_pin(self, why=''):
        with self.lock:
            self.pin = self.new_pin(); self.tokens.clear(); rs = list(self.remotes.values())
        for r in rs: r['ws'].send({'t': 'bye', 'why': why or 'The PIN was changed at the computer'}); r['ws'].close()
        self.to_host({'t': 'pin', 'pin': self.pin, 'why': why})

def make_handler(hub, secure):
    class H(http.server.BaseHTTPRequestHandler):
        server_version = '991ADeck'; protocol_version = 'HTTP/1.1'
        def log_message(self, *a): pass
        def peer_is_local(self): return ipaddress.ip_address(self.client_address[0].replace('::ffff:', '')).is_loopback
        def send_text(self, code, body, ctype='text/html; charset=utf-8', extra=None):
            b = body if isinstance(body, bytes) else body.encode()
            self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(b)))
            self.send_header('Cache-Control', 'no-store'); self.send_header('X-Content-Type-Options', 'nosniff'); self.send_header('Referrer-Policy', 'no-referrer')
            for k, v in (extra or {}).items(): self.send_header(k, v)
            self.end_headers(); self.wfile.write(b)
        def static(self, rel, ctype=None):
            p = os.path.normpath(os.path.join(ROOT, rel))
            r = os.path.relpath(p, ROOT).replace(os.sep, '/')
            # only the app's own files: never the certificate keys, settings or this program
            if (not p.startswith(ROOT + os.sep) or not os.path.isfile(p) or r.split('/')[0] in ('certs', '.venv') or r.startswith('.')
                    or os.path.splitext(p)[1].lower() not in ('.html', '.js', '.css', '.png', '.svg', '.ico', '.wav', '.json') or r == 'deck-settings.json'):
                return self.send_text(404, 'Not found', 'text/plain')
            ext_ = os.path.splitext(p)[1].lower()
            ct = ctype or {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.wav': 'audio/wav', '.ico': 'image/x-icon'}.get(ext_, 'application/octet-stream')
            self.send_text(200, open(p, 'rb').read(), ct)
        def ws_handshake(self):
            key = self.headers.get('Sec-WebSocket-Key')
            if not key or self.headers.get('Upgrade', '').lower() != 'websocket': self.send_text(400, 'WebSocket only', 'text/plain'); return None
            acc = base64.b64encode(hashlib.sha1((key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode()
            self.send_response(101); self.send_header('Upgrade', 'websocket'); self.send_header('Connection', 'Upgrade'); self.send_header('Sec-WebSocket-Accept', acc); self.end_headers()
            self.close_connection = True
            return WS(self.connection)
        def do_GET(self):
            u = urlparse(self.path); path = u.path
            if not secure:
                if path == '/ws/host':   # the app on this computer: loopback only, and only from the app's own page
                    origin = self.headers.get('Origin', '')
                    if not self.peer_is_local() or urlparse(origin).hostname not in ('localhost', '127.0.0.1') or urlparse(origin).port != HTTP_PORT:
                        return self.send_text(403, 'Forbidden', 'text/plain')
                    return self.host_socket()
                if path in ('/setup', '/setup/'): return self.send_text(200, setup_page(hub))
                if path == '/deck-ca.crt': return self.send_text(200, open(hub.info['ca_crt'], 'rb').read(), 'application/x-x509-ca-cert', {'Content-Disposition': 'inline; filename="Shack-Envy-CA.crt"'})   # inline: iPhone Safari offers to install it as a profile
                if not self.peer_is_local():   # everything else (the full app) is for this computer only
                    self.send_response(302); self.send_header('Location', '/setup'); self.send_header('Content-Length', '0'); self.end_headers(); return
                rel = 'index.html' if path in ('/', '') else path.lstrip('/')
                return self.static(rel)
            # HTTPS (phones)
            if path in ('/', '/remote', '/remote.html'): return self.static('remote.html')
            if path == '/ws/remote': return self.remote_socket(parse_qs(u.query).get('token', [''])[0])
            if path == '/deck-ca.crt': return self.send_text(200, open(hub.info['ca_crt'], 'rb').read(), 'application/x-x509-ca-cert', {'Content-Disposition': 'inline; filename="Shack-Envy-CA.crt"'})   # inline: iPhone Safari offers to install it as a profile
            if path in ('/favicon.ico',): return self.send_text(204, b'', 'image/x-icon')
            self.send_text(404, 'Not found', 'text/plain')
        def do_POST(self):
            if not (secure and urlparse(self.path).path == '/login'): return self.send_text(404, 'Not found', 'text/plain')
            ip = self.client_address[0]; now = time.time()
            ln = min(int(self.headers.get('Content-Length', '0') or 0), 2048)
            try: body = json.loads(self.rfile.read(ln) or b'{}')
            except ValueError: body = {}
            f = hub.fails.get(ip, [0, 0])
            if f[1] > now: return self.send_text(429, json.dumps({'ok': False, 'error': f'Too many wrong PINs. Try again in {int(f[1] - now) + 1} s.'}), 'application/json')
            if str(body.get('pin', '')).strip() != hub.pin:
                f[0] += 1; hub.total_fails += 1
                if f[0] >= 5: f = [0, now + 60]
                hub.fails[ip] = f
                if hub.total_fails >= 20: hub.total_fails = 0; hub.rotate_pin('Too many wrong PIN attempts on the network, so the PIN was changed')
                hub.to_host({'t': 'badpin', 'ip': ip})
                return self.send_text(403, json.dumps({'ok': False, 'error': 'Wrong PIN'}), 'application/json')
            hub.fails.pop(ip, None)
            tok = secrets.token_urlsafe(24)
            with hub.lock: hub.tokens[tok] = {'name': str(body.get('name', ''))[:40] or 'Phone', 'ip': ip, 't': now}
            self.send_text(200, json.dumps({'ok': True, 'token': tok}), 'application/json')
        def host_socket(self):
            ws = self.ws_handshake()
            if not ws: return
            old = hub.host; hub.host = ws
            if old: old.send({'t': 'replaced'}); old.close()
            ws.send(hub.hello())
            for r in list(hub.remotes.values()): r['ws'].send({'t': 'host', 'on': True})
            try:
                while True:
                    m = ws.recv()
                    if m is None: break
                    try: o = json.loads(m)
                    except ValueError: continue
                    t = o.get('t')
                    if t == 'to':
                        tgt = o.get('id'); payload = json.dumps(o.get('m'), separators=(',', ':'))
                        for k, r in list(hub.remotes.items()):
                            if tgt in ('*', k): r['ws'].send(payload)
                    elif t == 'kick':
                        r = hub.remotes.get(o.get('id'))
                        if r:
                            with hub.lock: hub.tokens.pop(r['token'], None)
                            r['ws'].send({'t': 'bye', 'why': 'Disconnected at the computer'}); r['ws'].close()
                    elif t == 'newpin': hub.rotate_pin(o.get('why', ''))
                    elif t == 'ping': ws.send({'t': 'pong'})
            except (ConnectionError, OSError, ValueError): pass
            finally:
                if hub.host is ws:
                    hub.host = None
                    for r in list(hub.remotes.values()): r['ws'].send({'t': 'host', 'on': False})
        def remote_socket(self, token):
            origin = urlparse(self.headers.get('Origin', ''))
            if token not in hub.tokens: return self.send_text(403, 'Log in with the PIN first', 'text/plain')
            if origin.port != HTTPS_PORT or origin.scheme != 'https': return self.send_text(403, 'Forbidden', 'text/plain')
            ws = self.ws_handshake()
            if not ws: return
            rid = secrets.token_hex(4); info = hub.tokens[token]
            hub.remotes[rid] = {'ws': ws, 'token': token, 'name': info['name'], 'ip': info['ip']}
            ws.send({'t': 'welcome', 'id': rid, 'host': bool(hub.host)})
            hub.to_host({'t': 'join', 'id': rid, 'name': info['name'], 'ip': info['ip']})
            try:
                while True:
                    m = ws.recv()
                    if m is None: break
                    if len(m) > 200000: continue
                    if token not in hub.tokens: break   # kicked or PIN changed
                    if hub.host: hub.host.send('{"t":"from","id":"%s","m":%s}' % (rid, m if m.lstrip().startswith(('{', '[')) else json.dumps(m)))
                    else: ws.send({'t': 'host', 'on': False})
            except (ConnectionError, OSError, ValueError): pass
            finally:
                hub.remotes.pop(rid, None); hub.to_host({'t': 'leave', 'id': rid})
    return H

def setup_page(hub):
    urls = hub.urls()
    links = ''.join(f'<p><a class="go" href="{u}">Open the remote: {u}</a></p>' for u in urls) or '<p>No network address found.</p>'
    return f'''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><title>Shack Envy – phone setup</title>
<style>body{{font:16px -apple-system,system-ui,sans-serif;background:#12151b;color:#e6e6e6;margin:0;padding:18px;line-height:1.45}}h1{{font-size:20px;color:#f5b301}}
a{{color:#5fd1c8}}.go,.dl{{display:block;padding:14px;border:2px solid #f5b301;border-radius:10px;text-align:center;font-weight:700;text-decoration:none;color:#f5b301}}
.box{{background:#1b2029;border:1px solid #2b3240;border-radius:10px;padding:12px;margin:12px 0}}code{{background:#0c0f14;padding:2px 5px;border-radius:4px}}</style>
<h1>Shack Envy · phone setup</h1>
<div class="box"><b>1. Install this computer's certificate</b> (once per phone). It lets the phone talk to the computer securely and use its microphone.
<p><a class="dl" href="/deck-ca.crt">Download the certificate</a></p>
<p>Check the code matches the one shown in the app's Remote panel on the computer: <code>{hub.info["fingerprint"]}</code></p>
<p><b>iPhone / iPad</b> (use Safari): tap the button above and choose <i>Allow</i>. Then, within a few minutes:</p><ol><li>Settings → <i>Profile Downloaded</i> (near the top) → Install → enter your passcode → Install.</li><li><b>Don't skip this:</b> Settings → General → About → scroll to the bottom → Certificate Trust Settings → switch <b>on</b> <i>Shack Envy Local CA</i> (it must be green) → Continue.</li><li>Close any old remote tab in Safari and open the remote again. The address bar should no longer say "Not Secure".</li></ol>
<p><b>Android:</b> Settings → Security &amp; privacy → More security settings → Encryption &amp; credentials → Install a certificate → <i>CA certificate</i> → pick the downloaded file (wording varies by phone).</p>
<p>The certificate only works for private home-network addresses and local names, so it can't be used for real websites.</p></div>
<div class="box"><b>2. Open the remote</b> and enter the PIN shown on the computer.{links}</div>'''

class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True; allow_reuse_address = True
    def handle_error(self, request, client_address): pass   # a phone dropping off mid-request isn't an error worth printing

def main():
    info = ensure_certs()
    hub = Hub(info)
    try: plain = Server(('0.0.0.0', HTTP_PORT), make_handler(hub, False))
    except OSError:
        print(f'Shack Envy is probably already running (port {HTTP_PORT} is in use).'); return
    sec = None
    try:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(info['crt'], info['key'])
        sec = Server(('0.0.0.0', HTTPS_PORT), make_handler(hub, True)); sec.socket = ctx.wrap_socket(sec.socket, server_side=True)
    except Exception as e:
        print('Phone remote unavailable:', e)
    for s in filter(None, (plain, sec)): threading.Thread(target=s.serve_forever, daemon=True).start()
    print(f'Shack Envy running.  This computer: http://localhost:{HTTP_PORT}/')
    for ip in info['ips']:
        if not ip.startswith('127.'): print(f'  Phones on this Wi-Fi: setup http://{ip}:{HTTP_PORT}/setup   remote https://{ip}:{HTTPS_PORT}/')
    print('  Keep this window open (you can minimise it). Close it to stop.')
    try:
        while True: time.sleep(3600)
    except KeyboardInterrupt: pass

if __name__ == '__main__':
    main()
