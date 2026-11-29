#!/usr/bin/env python3
"""改過旁白（narration）或配音文字（tts）之後的同步檢查。只用 Python 標準函式庫。

檢查三件事：
  1. 畫面裡每個 AT("關鍵字") ／ AT("幕", "關鍵字") 的關鍵字，都還存在於旁白中（改寫句子後最常壞的地方）
  2. 字幕（captions/cues.json）的文字都來自 narration，沒有混進 tts 用的同音字（例：手慧風）
  3. 每一幕都有配音檔（vo/<幕>.mp3 或 .wav）
  4. （有 --beats 時）幕與幕的切點落在拍子上（±1 格）；storyboard 某幕寫 "beat_sync": false 可略過
用法：
  python sync_check.py storyboard.json --html compositions/ --cues captions/cues.json --vo vo/
  python sync_check.py storyboard.json … --beats style/beats.json --timeline captions/timeline.json --fps 30
有任何一項不通過時結束碼為 1。
"""
import argparse, json, os, re, sys

AT1 = re.compile(r'\bAT\(\s*["\']([^"\']+)["\']\s*\)')
AT2 = re.compile(r'\bAT\(\s*["\'](s[\w-]*)["\']\s*,\s*["\']([^"\']+)["\']\s*\)')
CLEAN = re.compile(r'[\s，。、：；！？「」『』（）〈〉《》,.;:!?()\[\]]')


def files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
        else:
            for r, _, fs in os.walk(p):
                for f in fs:
                    if f.endswith(('.html', '.js', '.mjs', '.jsx', '.tsx', '.ts')) and f != 'timing.js' and 'node_modules' not in r:
                        yield os.path.join(r, f)


def main():
    ap = argparse.ArgumentParser(description='旁白／字幕／錨點／音檔同步檢查')
    ap.add_argument('storyboard')
    ap.add_argument('--html', nargs='*', default=['compositions'])
    ap.add_argument('--cues', default='captions/cues.json')
    ap.add_argument('--vo', default='vo')
    ap.add_argument('--beats', help='bgm.py --beats 產生的節拍格線（檢查切點踩拍）')
    ap.add_argument('--timeline', default='captions/timeline.json')
    ap.add_argument('--fps', type=float, default=30)
    a = ap.parse_args()
    sb_all = json.load(open(a.storyboard, encoding='utf-8'))['scenes']
    scenes = [s for s in sb_all if s.get('narration')]
    nar = {s['id']: s['narration'] for s in scenes}
    allnar = ''.join(nar.values())
    bad = 0

    print('1. AT() 關鍵字')
    seen = 0
    for f in files(a.html):
        src = open(f, encoding='utf-8', errors='ignore').read()
        for m in AT2.finditer(src):
            seen += 1
            sid, kw = m.groups()
            if sid in nar and kw not in nar[sid]:
                bad += 1; print(f'   ✗ {os.path.basename(f)}：AT("{sid}", "{kw}")　{sid} 的旁白裡沒有「{kw}」')
        for m in AT1.finditer(src):
            if AT2.match(src, m.start()):
                continue
            seen += 1
            kw = m.group(1)
            if kw not in allnar and not kw.startswith('s'):
                bad += 1; print(f'   ✗ {os.path.basename(f)}：AT("{kw}")　旁白裡沒有「{kw}」')
    print(f'   檢查 {seen} 個錨點')

    print('2. 字幕用字＝narration')
    if os.path.exists(a.cues):
        cues = json.load(open(a.cues, encoding='utf-8'))
        cues = cues.get('cues', cues) if isinstance(cues, dict) else cues
        flat = CLEAN.sub('', allnar)
        for c in cues:
            t = CLEAN.sub('', c.get('text', ''))
            if t and t not in flat:
                bad += 1; print(f'   ✗ 字幕「{c.get("text")}」不在旁白原文裡（混進 tts 同音字，或字幕沒重建）')
        for s in scenes:
            if s.get('tts'):
                diff = [(x, y) for x, y in zip(s['narration'], s['tts']) if x != y]
                print(f"   {s['id']} 用了 tts 替換：" + '、'.join(f'{x}→{y}' for x, y in diff[:6]))
    else:
        print(f'   － 找不到 {a.cues}，略過')

    print('3. 每幕都有配音')
    for s in scenes:
        if not any(os.path.exists(os.path.join(a.vo, s['id'] + e)) for e in ('.mp3', '.wav')):
            bad += 1; print(f"   ✗ {s['id']}：{a.vo}/ 裡沒有 {s['id']}.mp3 或 .wav")

    if a.beats:
        print('4. 切點踩拍')
        g = json.load(open(a.beats, encoding='utf-8'))
        if not os.path.exists(a.timeline):
            bad += 1; print(f'   ✗ 找不到 {a.timeline}（build_captions.py 產生）')
        else:
            tl = json.load(open(a.timeline, encoding='utf-8'))
            skip = {s['id'] for s in sb_all if s.get('beat_sync') is False}
            tol = 1 / a.fps + 1e-6
            for x in tl[1:]:
                if x['id'] in skip:
                    continue
                near = min(g['beats'], key=lambda b: abs(b - x['start']))
                if abs(near - x['start']) > tol:
                    bad += 1; print(f"   ✗ {x['id']} 從 {x['start']:.3f} 秒開始，最近的拍子在 {near:.3f} 秒（差 {abs(near - x['start']):.3f} 秒）→ 調整 lead／tail 或用 SNAP()")
            print(f"   {g['bpm']} BPM，檢查 {len(tl) - 1} 個切點")

    print(f'\n{"全部通過" if not bad else f"{bad} 個問題"}')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
