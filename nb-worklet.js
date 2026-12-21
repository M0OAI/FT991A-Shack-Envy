// Shack Envy: noise blanker audio worklet (runs inside the browser's audio thread).
// Copyright (C) 2026 the Shack Envy authors. SPDX-License-Identifier: GPL-3.0-or-later
class NoiseBlanker extends AudioWorkletProcessor {
  static get parameterDescriptors() { return [{name: 'enabled', defaultValue: 1}, {name: 'threshold', defaultValue: 7}]; }
  constructor() {
    super();
    this.D = Math.round(sampleRate * 0.003);          // 3 ms look-ahead so the blank can start before the click
    this.buf = new Float32Array(this.D); this.w = 0;
    this.rms = 0.01; this.prev = 0; this.blankLeft = 0; this.g = 1; this.count = 0; this.t = 0;
    this.post = Math.round(sampleRate * 0.004); this.atk = 1 / (sampleRate * 0.0004); this.rel = 1 / (sampleRate * 0.002);
    this.aRms = 1 - Math.exp(-1 / (sampleRate * 0.05));
  }
  process(inputs, outputs, p) {
    const inp = inputs[0][0], out = outputs[0][0]; if (!inp || !out) return true;
    const on = p.enabled[0] > 0.5, th = p.threshold[0];
    for (let i = 0; i < inp.length; i++) {
      const x = inp[i], dx = Math.abs(x - this.prev); this.prev = x;
      // impulse = a step between samples far sharper than normal audio produces (clicks have near-vertical edges)
      if (on && dx > th * this.rms && dx > 0.04) { if (this.blankLeft === 0) this.count++; this.blankLeft = this.D + this.post; }
      else this.rms += this.aRms * (dx - this.rms);   // only learn from clean audio
      const y = this.buf[this.w]; this.buf[this.w] = x; this.w = (this.w + 1) % this.D;
      if (this.blankLeft > 0) { this.blankLeft--; this.g = Math.max(0, this.g - this.atk); } else this.g = Math.min(1, this.g + this.rel);
      out[i] = y * this.g;
    }
    for (let c = 1; c < outputs[0].length; c++) outputs[0][c].set(out);
    this.t += inp.length;
    if (this.t >= sampleRate / 2) { this.port.postMessage(this.count * 2); this.count = 0; this.t = 0; }
    return true;
  }
}
registerProcessor('noise-blanker', NoiseBlanker);