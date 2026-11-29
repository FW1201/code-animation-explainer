#!/usr/bin/env python3
"""程式合成背景音樂（無授權疑慮、固定亂數種子可重現）。需要 numpy；要 mp3 再用 ffmpeg 轉。

用法：
  python bgm.py <秒數> <輸出.wav>                 # 一般：Cmaj7–Am7–Fmaj7–G 柔和鋪底＋琶音（立體聲）
  python bgm.py <秒數> <輸出.wav> --mode qin      # 五聲音階（宮商角徵羽）撥弦琴音＋低音持續音（單聲道）
  python bgm.py <秒數> <輸出.wav> --mode chip     # 8-bit：方波旋律＋三角波低音＋雜訊鼓，120 BPM（像素風）
  python bgm.py <秒數> <輸出.wav> --beats beats.json   # 另外輸出節拍格線（給 beat.js 的 BEAT(n)／BAR(n) 與 sync_check --beats）

舊的 bgm_qin.py 已併入 --mode qin，輸出完全相同。
"""
import argparse
import wave

import numpy as np

SR = 44100


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def general(dur):
    BPM = 84
    beat = 60 / BPM
    t = np.arange(int(SR * dur)) / SR
    prog = [[48, 55, 59, 64], [45, 52, 55, 60], [41, 48, 52, 57], [43, 50, 55, 59]]  # Cmaj7 Am7 Fmaj7 G
    bar = beat * 4 * 2  # 每和弦兩小節
    out = np.zeros_like(t)
    rng = np.random.default_rng(7)
    for i in range(int(dur / bar) + 1):
        ch = prog[i % 4]
        s = int(i * bar * SR)
        e = min(len(t), int((i + 1) * bar * SR + SR * 1.5))
        if s >= len(t):
            break
        tt = np.arange(e - s) / SR
        env = np.minimum(1, tt / 1.2) * np.minimum(1, np.maximum(0, (bar + 1.5 - tt) / 1.5))
        for m in ch:
            f = hz(m)
            out[s:e] += 0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt)
                                      + 0.2 * np.sin(2 * np.pi * 2 * f * tt))
        arp = [ch[1] + 12, ch[2] + 12, ch[3] + 12, ch[2] + 12]  # 琶音：八分音符
        for k in range(16):
            if rng.random() < 0.25:
                continue
            ps = s + int(k * beat / 2 * SR)
            pe = min(len(t), ps + int(SR * 1.6))
            if ps >= len(t):
                break
            pt = np.arange(pe - ps) / SR
            f = hz(arp[k % 4])
            out[ps:pe] += 0.035 * np.exp(-pt * 3.2) * (np.sin(2 * np.pi * f * pt) + 0.3 * np.sin(2 * np.pi * 2 * f * pt)) * np.minimum(1, pt / 0.005)
    # 簡單一階低通
    a = 0.18
    y = np.empty_like(out)
    acc = 0.0
    for i in range(len(out)):
        acc += a * (out[i] - acc)
        y[i] = acc
    fade = np.minimum(1, np.minimum(t / 3, (dur - t) / 4))
    y *= fade
    y = y / (np.max(np.abs(y)) + 1e-12) * 0.6
    return np.stack([y, np.roll(y, 300)], 1)


def qin(dur):
    rng = np.random.default_rng(928)
    n = int(SR * dur)
    out = np.zeros(n)
    PENTA = [0, 2, 4, 7, 9]  # 宮 商 角 徵 羽（D 調）
    scale = [50 + o * 12 + p for o in (0, 1, 2) for p in PENTA]

    def pluck(t0, midi, amp, d=3.2, slide=0.0):
        s = int(t0 * SR)
        e = min(n, s + int(d * SR))
        if s >= n:
            return
        t = np.arange(e - s) / SR
        f = hz(midi) * (1 + slide * np.exp(-t * 9))  # 起音的小滑音（吟猱感）
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.zeros_like(t)
        for k, a in enumerate([1, 0.55, 0.32, 0.18, 0.1, 0.06], 1):
            sig += a * np.sin(k * ph) * np.exp(-t * (1.6 + 1.1 * k))
        sig *= np.minimum(1, t / 0.004)
        out[s:e] += amp * sig

    t = np.arange(n) / SR
    drone = 0.035 * (np.sin(2 * np.pi * hz(38) * t) + 0.5 * np.sin(2 * np.pi * hz(45) * t)) * (0.7 + 0.3 * np.sin(2 * np.pi * t / 11))
    out += drone * np.minimum(1, t / 4) * np.minimum(1, (dur - t) / 4)
    beat = 0.82
    idx = 6
    tt = 1.5
    while tt < dur - 3:
        idx = int(np.clip(idx + rng.choice([-2, -1, -1, 1, 1, 2, 0]), 2, len(scale) - 3))
        pluck(tt, scale[idx], 0.16, slide=rng.choice([0, 0, 0.012, -0.01]))
        if rng.random() < 0.22:
            pluck(tt, scale[idx] - 12, 0.08)  # 八度散音
        if rng.random() < 0.18:
            pluck(tt + beat / 2, scale[idx + 1], 0.09)
        tt += beat * rng.choice([1, 1, 1, 2, 1.5])
        if rng.random() < 0.08:
            tt += beat * 2  # 留白
    rev = np.zeros_like(out)
    for d, g in [(0.083, 0.32), (0.127, 0.24), (0.191, 0.17), (0.263, 0.11)]:
        k = int(d * SR)
        rev[k:] += g * out[:-k]
    out = out + rev
    out /= np.max(np.abs(out)) + 1e-9
    out *= 0.8
    return out[:, None]


def chip(dur):
    BPM = 120
    beat = 60 / BPM
    n = int(SR * dur)
    out = np.zeros(n)
    rng = np.random.default_rng(8)
    sq = lambda f, t: np.sign(np.sin(2 * np.pi * f * t)) * 0.5
    tri = lambda f, t: 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f * t))
    prog = [57, 53, 48, 55]  # Am F C G 根音
    scale = [0, 3, 5, 7, 10, 12]
    for b in range(int(dur / beat) + 1):
        t0 = b * beat
        s0 = int(t0 * SR)
        if s0 >= n:
            break
        root = prog[(b // 8) % 4]
        e = min(n, s0 + int(beat * SR))
        tt = np.arange(e - s0) / SR
        out[s0:e] += 0.22 * tri(hz(root - 12), tt) * np.exp(-tt * 2)            # 低音
        if b % 2 == 0:                                                            # 鼓：雜訊衰減
            k = min(n, s0 + int(0.08 * SR))
            out[s0:k] += 0.18 * rng.uniform(-1, 1, k - s0) * np.exp(-np.arange(k - s0) / SR * 60)
        for half in (0, 1):                                                      # 八分音符旋律
            if rng.random() < 0.3:
                continue
            m = root + 12 + scale[rng.integers(len(scale))]
            a = s0 + int(half * beat / 2 * SR)
            z = min(n, a + int(beat / 2 * 0.8 * SR))
            if a >= n:
                break
            ttt = np.arange(z - a) / SR
            out[a:z] += 0.12 * sq(hz(m), ttt) * np.minimum(1, (z - a - np.arange(z - a)) / (0.01 * SR))
    t = np.arange(n) / SR
    out *= np.minimum(1, np.minimum(t / 1.0, (dur - t) / 2.0))
    out /= np.max(np.abs(out)) + 1e-9
    out *= 0.7
    return out[:, None]


BPM = {'general': 84, 'qin': 60 / 0.82, 'chip': 120}
BEATS_PER_BAR = {'general': 4, 'qin': 4, 'chip': 4}


def beat_grid(mode, dur):
    """節拍格線：beats[i] 是第 i 拍（0 起算）的秒數；bars[j] 是第 j 小節開頭。"""
    step = 60 / BPM[mode]
    beats = [round(i * step, 4) for i in range(int(dur / step) + 1)]
    return {'mode': mode, 'bpm': round(BPM[mode], 3), 'beat_sec': round(step, 4), 'beats_per_bar': BEATS_PER_BAR[mode],
            'beats': beats, 'bars': beats[::BEATS_PER_BAR[mode]], 'duration': dur}


MODES = {'general': general, 'qin': qin, 'chip': chip}


def write(path, data):
    w = wave.open(path, 'wb')
    w.setnchannels(data.shape[1])
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(data, -1, 1) * 32767).astype('<i2').tobytes())
    w.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description='程式合成背景音樂')
    ap.add_argument('seconds', nargs='?', type=float, default=480)
    ap.add_argument('out', nargs='?', default='bgm.wav')
    ap.add_argument('--mode', choices=sorted(MODES), default='general')
    ap.add_argument('--beats', help='另外輸出節拍格線 JSON（例：style/beats.json），並寫一份同名 .js 給頁面載入')
    a = ap.parse_args(argv)
    write(a.out, MODES[a.mode](a.seconds))
    print(f'{a.out}：{a.seconds:g} 秒，{a.mode}')
    if a.beats:
        import json
        import os
        g = beat_grid(a.mode, a.seconds)
        json.dump(g, open(a.beats, 'w', encoding='utf-8'), indent=1)
        js = os.path.splitext(a.beats)[0] + '.js'
        open(js, 'w', encoding='utf-8').write('// bgm.py 產生，不要手改\nwindow.BEATS = ' + json.dumps(g) + ';\n')
        print(f'節拍格線：{g["bpm"]} BPM、{len(g["beats"])} 拍 → {a.beats}、{js}')


if __name__ == '__main__':
    main()
