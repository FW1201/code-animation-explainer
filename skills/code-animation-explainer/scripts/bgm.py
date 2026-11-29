#!/usr/bin/env python3
"""程式合成背景音樂（無授權疑慮、固定亂數種子可重現）。需要 numpy；要 mp3 再用 ffmpeg 轉。

用法：
  python bgm.py <秒數> <輸出.wav>                 # 一般：Cmaj7–Am7–Fmaj7–G 柔和鋪底＋琶音（立體聲）
  python bgm.py <秒數> <輸出.wav> --mode qin      # 五聲音階（宮商角徵羽）撥弦琴音＋低音持續音（單聲道）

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


MODES = {'general': general, 'qin': qin}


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
    a = ap.parse_args(argv)
    write(a.out, MODES[a.mode](a.seconds))
    print(f'{a.out}：{a.seconds:g} 秒，{a.mode}')


if __name__ == '__main__':
    main()
