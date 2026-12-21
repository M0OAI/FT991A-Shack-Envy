// Shack Envy: noise reduction audio worklet (like the radio's DNR, for the audio played and recorded in the app).
// Copyright (C) 2026 the Shack Envy authors. SPDX-License-Identifier: GPL-3.0-or-later
//
// Spectral noise reduction: the audio is cut into overlapping 512-sample frames, each frame's spectrum is compared
// with a running estimate of the steady background noise (hiss), and frequency bins that are mostly noise are turned
// down. Speech, which comes and goes, rises well above the noise estimate and passes. Gains are smoothed over time and
// across neighbouring bins to keep the "watery" artefacts down. Delay: one frame (about 11 ms at 48 kHz).
class NoiseReduction extends AudioWorkletProcessor {
  static get parameterDescriptors() { return [{name: 'enabled', defaultValue: 0}, {name: 'level', defaultValue: 6}]; }
  constructor() {
    super();
    const N = this.N = 512, H = this.H = N / 2, B = this.B = N / 2 + 1;
    this.win = new Float32Array(N); for (let i = 0; i < N; i++) this.win[i] = Math.sqrt(0.5 - 0.5 * Math.cos(2 * Math.PI * (i + 0.5) / N));   // sqrt-Hann: perfect rebuild at 50% overlap
    this.inBuf = new Float32Array(N); this.inN = H;          // the first half-frame starts as silence
    this.outBuf = new Float32Array(N); this.outQ = new Float32Array(H * 4); this.qR = 0; this.qW = H; this.qLen = H;   // pre-filled with one hop of silence: the delay
    this.re = new Float32Array(N); this.im = new Float32Array(N);
    this.P = new Float32Array(B); this.noise = new Float32Array(B).fill(1e-6); this.G = new Float32Array(B).fill(1); this.Gs = new Float32Array(B);
    this.frames = 0; this.cut = 0; this.cutN = 0; this.t = 0;
    // bit-reversal table and twiddles for an in-place radix-2 FFT
    this.rev = new Uint16Array(N); const bits = Math.log2(N); for (let i = 0; i < N; i++) { let r = 0; for (let b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b); this.rev[i] = r; }
    this.cs = new Float32Array(N / 2); this.sn = new Float32Array(N / 2); for (let i = 0; i < N / 2; i++) { this.cs[i] = Math.cos(2 * Math.PI * i / N); this.sn[i] = -Math.sin(2 * Math.PI * i / N); }
    const fr = sampleRate / H;                                // frames per second
    this.aP = 1 - Math.exp(-1 / (fr * 0.02));                 // spectrum smoothing ~20 ms
    // noise = the lowest level each bin has had over the last ~1.6 s (speech always has gaps; steady hiss doesn't),
    // kept as 4 sub-windows of ~0.4 s so a change in the hiss is followed within a couple of seconds
    this.subLen = Math.max(4, Math.round(fr * 0.4)); this.subN = 0; this.curMin = new Float32Array(B).fill(1e9);
    this.mins = Array.from({length: 4}, () => new Float32Array(B).fill(1e9)); this.mi = 0;
  }
  fft(re, im, inv) {
    const N = this.N, rev = this.rev;
    for (let i = 0; i < N; i++) { const j = rev[i]; if (j > i) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
    for (let size = 2; size <= N; size <<= 1) {
      const half = size >> 1, step = N / size;
      for (let s = 0; s < N; s += size) for (let k = 0; k < half; k++) {
        const c = this.cs[k * step], sn = inv ? -this.sn[k * step] : this.sn[k * step], a = s + k, b = a + half;
        const tr = re[b] * c - im[b] * sn, ti = re[b] * sn + im[b] * c;
        re[b] = re[a] - tr; im[b] = im[a] - ti; re[a] += tr; im[a] += ti;
      }
    }
  }
  frame(on, level) {
    const N = this.N, B = this.B, re = this.re, im = this.im, P = this.P, nz = this.noise, G = this.G, Gs = this.Gs;
    for (let i = 0; i < N; i++) { re[i] = this.inBuf[i] * this.win[i]; im[i] = 0; }
    this.fft(re, im, false);
    // level 1..15: how hard noise is pushed down (over-subtraction) and how deep the floor goes (-6 .. -27 dB)
    const over = 1 + level * 0.25, floor = Math.pow(10, -(4.5 + level * 1.5) / 20);
    let cut = 0;
    for (let k = 0; k < B; k++) {
      const p = re[k] * re[k] + im[k] * im[k];
      P[k] += this.aP * (p - P[k]);
      if (P[k] < this.curMin[k]) this.curMin[k] = P[k];
      const m = Math.min(this.mins[0][k], this.mins[1][k], this.mins[2][k], this.mins[3][k], this.curMin[k]);
      nz[k] = 1.5 * m;                                       // the minimum sits below the average noise; lift it back
      const g = Math.max(floor, 1 - over * nz[k] / (P[k] + 1e-12));
      G[k] = g > G[k] ? G[k] + 0.6 * (g - G[k]) : G[k] + 0.25 * (g - G[k]);   // opens fast for speech, closes gently
    }
    for (let k = 0; k < B; k++) { Gs[k] = (G[Math.max(0, k - 1)] + 2 * G[k] + G[Math.min(B - 1, k + 1)]) / 4; cut += 1 - Gs[k]; }
    this.frames++; this.cut += cut / B; this.cutN++;
    if (++this.subN >= this.subLen) { this.mins[this.mi].set(this.curMin); this.mi = (this.mi + 1) % 4; this.curMin.fill(1e9); this.subN = 0; }
    if (on) for (let k = 0; k < B; k++) { const g = Gs[k]; re[k] *= g; im[k] *= g; if (k > 0 && k < N / 2) { re[N - k] = re[k]; im[N - k] = -im[k]; } }
    this.fft(re, im, true);
    const out = this.outBuf;
    for (let i = 0; i < N; i++) out[i] += re[i] / N * this.win[i];
    // the first half of out is finished: queue it, then slide
    for (let i = 0; i < this.H; i++) { this.outQ[this.qW] = out[i]; this.qW = (this.qW + 1) % this.outQ.length; }
    this.qLen += this.H;
    out.copyWithin(0, this.H); out.fill(0, this.H);
  }
  process(inputs, outputs, p) {
    const inp = inputs[0][0], out = outputs[0][0]; if (!out) return true;
    const on = p.enabled[0] > 0.5, level = p.level[0], n = out.length, H = this.H;
    for (let i = 0; i < n; i++) {
      this.inBuf[this.inN++] = inp ? inp[i] : 0;
      if (this.inN === this.N) { this.frame(on, level); this.inBuf.copyWithin(0, H); this.inN = H; }
    }
    for (let i = 0; i < n; i++) { if (this.qLen > 0) { out[i] = this.outQ[this.qR]; this.qR = (this.qR + 1) % this.outQ.length; this.qLen--; } else out[i] = 0; }
    for (let c = 1; c < outputs[0].length; c++) outputs[0][c].set(out);
    this.t += n;
    if (this.t >= sampleRate / 2) { this.port.postMessage(on && this.cutN ? Math.round(100 * this.cut / this.cutN) : 0); this.cut = 0; this.cutN = 0; this.t = 0; }
    return true;
  }
}
registerProcessor('noise-reduction', NoiseReduction);
