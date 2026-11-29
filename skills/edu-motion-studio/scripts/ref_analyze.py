#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Ported from OpenMontage (AGPL-3.0) @ 2e003e6
#   tools/analysis/video_analyzer.py   (keyframe timestamps, pacing classes, Farneback motion classification)
#   tools/analysis/scene_detect.py     (PySceneDetect + ffmpeg scene filter fallback, lavfi path escaping)
#   tools/analysis/audio_energy.py     (ebur128 momentary loudness → per-second energy profile)
#   tools/analysis/transcript_fetcher.py, video_downloader.py (youtube-transcript-api / yt-dlp)
# Modified by FW1201: standalone CLI without tools.base_tool / tool_registry, numpy k-means palette,
#   contact sheet, speech-rate for Chinese, SRT/VTT input, reference-analysis.md skeleton in Chinese.
"""參考影片分析：把「我想做得像這支」變成可以直接用的數據，給方向板第四套邏輯「照這支做」。

用法：
  python ref_analyze.py 參考.mp4 --out ref/                     # 本地影片（建議）
  python ref_analyze.py 參考.mp4 --out ref/ --transcript 參考.srt  # 附字幕檔，算語速
  python ref_analyze.py "https://youtu.be/…" --out ref/          # 網址：yt-dlp 下載 ≤720p 到 ref/ 僅供分析
選項：--threshold 0.3（ffmpeg 切點門檻）、--min-shot 0.8（最短鏡頭秒數）、--max-frames 24、--lang zh

輸出（都在 --out）：
  reference-analysis.json   鏡頭切點、鏡頭長統計、節奏分類、每鏡頭動態分類、關鍵幀、色盤、響度曲線、語速
  frames/NNN.jpg、contact.jpg  關鍵幀與一張總覽圖（給 Agent 用眼睛看）
  reference-analysis.md     「保留什麼／改變什麼」與五面向拆解的骨架，由 Agent 看圖後填寫

需要：ffmpeg／ffprobe。選用：numpy（色盤）、scenedetect＋opencv（切點更準、動態分類）、
yt-dlp（網址）、youtube-transcript-api（YouTube 字幕）。
只分析結構與節奏；不複製畫面、角色與音樂。
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

YT = re.compile(r'(youtube\.com|youtu\.be)', re.I)


def run(cmd, timeout=600):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def probe(path):
    r = run(['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_format', '-show_streams', path])
    d = json.loads(r.stdout or '{}')
    v = next((s for s in d.get('streams', []) if s.get('codec_type') == 'video'), {})
    a = next((s for s in d.get('streams', []) if s.get('codec_type') == 'audio'), None)
    num, _, den = (v.get('r_frame_rate') or '30/1').partition('/')
    fps = float(num) / float(den or 1) if float(den or 1) else 30.0
    return {'duration': float(d.get('format', {}).get('duration', 0)), 'width': v.get('width'),
            'height': v.get('height'), 'fps': round(fps, 3), 'has_audio': a is not None}


# ---------- 下載（網址才需要）----------

def download(url, out):
    try:
        import yt_dlp
    except ImportError:
        sys.exit('分析網址需要 yt-dlp：python3 -m pip install yt-dlp（或先自行下載成本地檔）')
    opts = {'format': 'bestvideo[height<=720]+bestaudio/best[height<=720]/best', 'merge_output_format': 'mp4',
            'outtmpl': os.path.join(out, 'reference_video.%(ext)s'), 'noplaylist': True, 'quiet': True,
            'no_warnings': True, 'writesubtitles': True, 'writeautomaticsub': True,
            'subtitleslangs': ['zh-Hant', 'zh-TW', 'zh', 'zh-Hans', 'en'], 'subtitlesformat': 'srt/vtt/best'}
    with yt_dlp.YoutubeDL(opts) as y:
        info = y.extract_info(url, download=True)
    vid = next((os.path.join(out, f) for f in sorted(os.listdir(out))
                if f.startswith('reference_video.') and f.rsplit('.', 1)[-1] in ('mp4', 'mkv', 'webm')), None)
    subs = next((os.path.join(out, f) for f in sorted(os.listdir(out))
                 if f.startswith('reference_video.') and f.rsplit('.', 1)[-1] in ('srt', 'vtt')), None)
    meta = {k: info.get(k) for k in ('title', 'uploader', 'webpage_url', 'upload_date', 'duration')}
    return vid, subs, meta


def youtube_transcript(url, langs):
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
    except ImportError:
        return None
    m = re.search(r'(?:v=|youtu\.be/|shorts/)([\w-]{11})', url)
    if not m:
        return None
    try:
        r = YouTubeTranscriptApi().fetch(m.group(1), languages=langs)
        return [{'start': round(s.start, 3), 'end': round(s.start + s.duration, 3), 'text': s.text} for s in r.snippets]
    except Exception:
        return None


# ---------- 字幕 ----------

TS = re.compile(r'(\d+):(\d{2}):(\d{2})[.,](\d{3})\s*-->\s*(\d+):(\d{2}):(\d{2})[.,](\d{3})')


def read_subs(path):
    segs, cur = [], None
    for line in open(path, encoding='utf-8-sig', errors='replace'):
        m = TS.search(line)
        if m:
            g = list(map(int, m.groups()))
            cur = {'start': g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000,
                   'end': g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000, 'text': ''}
            segs.append(cur)
        elif cur is not None and line.strip() and not line.strip().isdigit() and not line.startswith('WEBVTT'):
            cur['text'] += re.sub(r'<[^>]+>', '', line.strip())
    out = []
    for s in segs:  # 自動字幕常有重複滾動行
        if s['text'] and (not out or s['text'] != out[-1]['text']):
            out.append(s)
    return out


def speech_rate(segs, lang):
    if not segs:
        return None
    spoken = sum(max(0.0, s['end'] - s['start']) for s in segs)
    text = ''.join(s['text'] for s in segs)
    if lang.startswith('zh') or re.search(r'[\u4e00-\u9fff]', text):
        n = len(re.findall(r'[\u4e00-\u9fff]', text))
        return {'unit': '字／秒', 'value': round(n / spoken, 2) if spoken else None, 'chars': n, 'spoken_sec': round(spoken, 1)}
    n = len(text.split())
    return {'unit': 'words/min', 'value': round(n / spoken * 60, 1) if spoken else None, 'words': n, 'spoken_sec': round(spoken, 1)}


# ---------- 切點 ----------

def escape_lavfi(path):
    p = os.path.abspath(path).replace('\\', '/')
    if "'" in p:
        raise ValueError('路徑含單引號，ffmpeg lavfi 無法處理；請改檔名')
    return ''.join('\\' + c if c in '\\:,[];' else c for c in p)


def cuts_pyscenedetect(path, min_shot):
    from scenedetect import SceneManager, open_video
    from scenedetect.detectors import ContentDetector
    v = open_video(path)
    sm = SceneManager()
    sm.add_detector(ContentDetector(threshold=27.0, min_scene_len=max(1, int(min_shot * v.frame_rate))))
    sm.detect_scenes(v)
    sec = lambda tc: tc.seconds if isinstance(getattr(type(tc), 'seconds', None), property) else tc.get_seconds()
    return [round(sec(a), 3) for a, _ in sm.get_scene_list()][1:]


def cuts_ffmpeg(path, threshold, min_shot):
    r = run(['ffprobe', '-v', 'quiet', '-show_entries', 'frame=pts_time', '-of', 'json', '-f', 'lavfi',
             f"movie='{escape_lavfi(path)}',select='gt(scene,{threshold})'"])
    pts = sorted(float(f['pts_time']) for f in json.loads(r.stdout or '{}').get('frames', []) if 'pts_time' in f)
    out, last = [], 0.0
    for t in pts:
        if t - last >= min_shot:
            out.append(round(t, 3))
            last = t
    return out


def shots_from_cuts(cuts, dur):
    pts = [0.0] + [c for c in cuts if 0 < c < dur] + [dur]
    return [{'index': i, 'start': round(a, 3), 'end': round(b, 3), 'duration': round(b - a, 3)}
            for i, (a, b) in enumerate(zip(pts, pts[1:])) if b - a > 0.05]


def pacing(durs):
    if not durs:
        return 'variable'
    avg = sum(durs) / len(durs)
    return ('slow_contemplative' if avg > 10 else 'steady_educational' if avg > 5 else
            'dynamic_social' if avg > 2 else 'rapid_fire')


PACING_ZH = {'slow_contemplative': '慢、沉思', 'steady_educational': '穩定講解', 'dynamic_social': '短影音節奏',
             'rapid_fire': '快切', 'variable': '無法判斷'}


def stats(durs):
    if not durs:
        return {}
    s = sorted(durs)
    med = s[len(s) // 2] if len(s) % 2 else (s[len(s) // 2 - 1] + s[len(s) // 2]) / 2
    return {'count': len(s), 'mean': round(sum(s) / len(s), 2), 'median': round(med, 2),
            'min': round(s[0], 2), 'max': round(s[-1], 2)}


# ---------- 關鍵幀、色盤、總覽圖 ----------

def keyframe_times(shots, max_frames):
    ts = []
    for s in shots:
        ts.append(s['start'] + min(0.1, s['duration'] / 4))
        if s['duration'] > 3.0:
            ts.append(s['start'] + s['duration'] / 2)
    ts = sorted(set(round(t, 3) for t in ts))
    if len(ts) > max_frames:
        step = len(ts) / max_frames
        ts = [ts[int(i * step)] for i in range(max_frames)]
    return ts


def extract_frames(path, times, fdir):
    os.makedirs(fdir, exist_ok=True)
    out = []
    for i, t in enumerate(times, 1):
        f = os.path.join(fdir, f'{i:03d}.jpg')
        run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1',
             '-vf', 'scale=640:-2', '-q:v', '3', f])
        if os.path.exists(f):
            out.append({'file': os.path.relpath(f, os.path.dirname(fdir)), 'time': t})
    return out


def contact_sheet(fdir, n, out):
    if not n:
        return None
    cols = 4 if n > 4 else n
    rows = (n + cols - 1) // cols
    run(['ffmpeg', '-y', '-v', 'error', '-framerate', '1', '-start_number', '1', '-i', os.path.join(fdir, '%03d.jpg'),
         '-frames:v', '1', '-vf', f'scale=480:-2,tile={cols}x{rows}:padding=6:color=white', out])
    return os.path.basename(out) if os.path.exists(out) else None


def palette(path, times, k=6):
    try:
        import numpy as np
    except ImportError:
        return None
    px = []
    for t in times:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1',
                            '-vf', 'scale=64:36', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
        if len(r.stdout) == 64 * 36 * 3:
            px.append(np.frombuffer(r.stdout, dtype=np.uint8).reshape(-1, 3))
    if not px:
        return None
    X = np.concatenate(px).astype(float)
    # 決定性 k-means：初始中心取亮度排序後的分位點
    order = np.argsort(X @ [0.299, 0.587, 0.114])
    C = X[order[np.linspace(0, len(X) - 1, k).astype(int)]].copy()
    for _ in range(20):
        lab = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(-1), 1)
        for j in range(k):
            if (lab == j).any():
                C[j] = X[lab == j].mean(0)
    share = np.bincount(lab, minlength=k) / len(X)
    res = sorted(({'hex': '#%02x%02x%02x' % tuple(int(round(v)) for v in C[j]), 'share': round(float(share[j]), 3)}
                  for j in range(k) if share[j] > 0), key=lambda x: -x['share'])
    return res


def motion_types(path, shots):
    """移植自 OpenMontage：Farneback 光流。低流量＝靜態、均勻流＝推拉搖移一張圖、不均勻＝畫面內有物件在動。"""
    try:
        import cv2
        import numpy as np
    except ImportError:
        return None
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return None
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    def frame(t):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(t * fps))
        ok, f = cap.read()
        return f if ok else None

    out = []
    for s in shots:
        d = s['duration']
        if d < 0.3:
            out.append('static_image')
            continue
        gap = min(0.4, d / 3)
        ts = [s['start'] + d * p for p in (0.25, 0.5, 0.75) if s['start'] + d * p + gap <= s['end']] or [s['start'] + 0.1]
        var, mag = [], []
        for t in ts:
            a, b = frame(t), frame(t + gap)
            if a is None or b is None:
                continue
            h, w = a.shape[:2]
            if h > 360:
                a = cv2.resize(a, (int(w * 360 / h), 360))
                b = cv2.resize(b, (int(w * 360 / h), 360))
            fl = cv2.calcOpticalFlowFarneback(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY),
                                              None, 0.5, 3, 15, 3, 5, 1.2, 0)
            m = np.sqrt(fl[..., 0] ** 2 + fl[..., 1] ** 2)
            mag.append(float(m.mean()))
            var.append(float(m.var()))
        if not var:
            out.append('unknown')
        elif sum(mag) / len(mag) < 0.5:
            out.append('static_image')
        elif sum(var) / len(var) < 2.0:
            out.append('animated_still')
        else:
            out.append('motion_clip')
    cap.release()
    return out


MOTION_ZH = {'static_image': '靜止畫面', 'animated_still': '一張圖推拉搖移', 'motion_clip': '畫面內有物件在動', 'unknown': '無法判斷'}


# ---------- 響度 ----------

def loudness(path, quiet_lufs=-40):
    r = run(['ffmpeg', '-v', 'info', '-i', path, '-vn', '-af', 'ebur128', '-f', 'null', '-'])
    pts = [(float(m.group(1)), float(m.group(2)))
           for m in re.finditer(r't:\s*([\d.]+)\s+.*?M:\s*(-?[\d.]+)', r.stderr)]
    if not pts:
        return None
    per = []
    for sec in range(int(pts[-1][0]) + 1):
        v = [m for t, m in pts if sec <= t < sec + 1 and m > -120]
        per.append(round(sum(v) / len(v), 1) if v else -120.0)
    quiet, run_start = [], None
    for i, v in enumerate(per + [0]):
        if v <= quiet_lufs and run_start is None:
            run_start = i
        elif v > quiet_lufs and run_start is not None:
            if i - run_start >= 1:
                quiet.append([run_start, i])
            run_start = None
    act = [v for v in per if v > -120]
    peak = max(range(len(per)), key=lambda i: per[i]) if act else None
    return {'per_second_lufs': per, 'quiet_spans_sec': quiet, 'peak_sec': peak,
            'mean_active_lufs': round(sum(act) / len(act), 1) if act else None}


# ---------- 報告 ----------

def write_md(res, path):
    st = res['shots_stats']
    pr = res.get('speech_rate') or {}
    pal = ' '.join(f"`{c['hex']}`({c['share']:.0%})" for c in (res.get('palette') or [])) or '（沒有 numpy，未抽色）'
    mt = res.get('motion_summary') or {}
    lines = [
        '# 參考影片分析', '',
        f"- 來源：{res['source'].get('url') or res['source']['path']}" + (f"（{res['source']['meta'].get('title')}）" if res['source'].get('meta', {}).get('title') else ''),
        f"- 片長 {res['video']['duration']:.1f} 秒、{res['video']['width']}×{res['video']['height']}、{res['video']['fps']} fps",
        f"- 鏡頭 {st.get('count', 0)} 個；平均 {st.get('mean', 0)} 秒、中位數 {st.get('median', 0)} 秒；每分鐘 {res['cuts_per_minute']} 刀；節奏：{PACING_ZH[res['pacing']]}",
        f"- 動態：" + ('、'.join(f'{MOTION_ZH[k]} {v}' for k, v in mt.items()) if mt else '（沒有 opencv，未分類；請看關鍵幀判斷）'),
        f"- 語速：{pr.get('value')} {pr.get('unit')}" if pr else '- 語速：（沒有字幕）',
        f"- 色盤：{pal}",
        f"- 總覽圖：`{res.get('contact_sheet')}`；關鍵幀在 `frames/`", '',
        '## 五面向拆解（每個鏡頭群組，看關鍵幀後填；不適用寫 N/A，不要留白）', '',
        '| 鏡頭群組 | 主體 | 主體動作 | 場景（疊字／圖形另列）| 構圖與景別 | 鏡頭（速度、高度、角度、運鏡）|',
        '|---|---|---|---|---|---|',
        '| 001–00? |  |  |  |  |  |', '',
        '## 保留什麼／改變什麼', '',
        '| 面向 | 參考影片 | 保留 | 改成 |', '|---|---|---|---|',
        f"| 節奏 | 平均鏡頭 {st.get('mean', 0)} 秒 |  |  |",
        '| 開場鉤子 |  |  |  |', '| 結構 |  |  |  |', '| 視覺處理 |  |  |  |',
        f"| 色彩 | {pal} |  |  |",
        f"| 旁白語速 | {pr.get('value', '—')} {pr.get('unit', '')} |  |  |",
        '| 字幕與字卡 |  |  |  |', '| 聲音 |  |  |  |', '',
        '## 它為什麼有效（2–3 點，具體）', '', '1. ', '2. ', '',
        '## 轉成風格卡', '',
        '- 色盤 → `colors`（跑 `style_apply.py` 檢查對比）', '- 鏡頭長、切點密度 → `motion` 的停留與轉場時長',
        '- 結構 → `storyboard.json` 的幕數與 `role` 骨架', '- 只取結構與節奏；畫面、角色、音樂不複製。', '',
    ]
    open(path, 'w', encoding='utf-8').write('\n'.join(lines))


def analyze(src, out, threshold=0.3, min_shot=0.8, max_frames=24, transcript=None, lang='zh'):
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        sys.exit('需要 ffmpeg／ffprobe（python scripts/doctor.py 會印出安裝指令）')
    os.makedirs(out, exist_ok=True)
    source = {'path': src}
    subs_path = transcript
    segs = None
    if re.match(r'https?://', src):
        source = {'url': src}
        path, auto_subs, meta = download(src, out)
        if not path:
            sys.exit('下載失敗：沒有找到影片檔')
        source.update(path=os.path.relpath(path, out), meta=meta)
        if YT.search(src):
            segs = youtube_transcript(src, [lang, 'zh-Hant', 'zh-TW', 'zh-Hans', 'en'])
        subs_path = subs_path or auto_subs
    else:
        path = src
        if not os.path.exists(path):
            sys.exit(f'找不到影片：{path}')
    if segs is None and subs_path:
        segs = read_subs(subs_path)
    v = probe(path)
    cuts, method = cuts_ffmpeg(path, threshold, min_shot), 'ffmpeg'
    try:  # 有 PySceneDetect 時取聯集：兩者各有漏抓（純色切換、緩慢溶接）
        extra = cuts_pyscenedetect(path, min_shot)
        for c in extra:
            if all(abs(c - x) >= min_shot for x in cuts):
                cuts.append(c)
        cuts.sort()
        method = 'ffmpeg+pyscenedetect'
    except ImportError:
        pass
    shots = shots_from_cuts(cuts, v['duration'])
    mts = motion_types(path, shots)
    if mts:
        for s, m in zip(shots, mts):
            s['motion'] = m
    times = keyframe_times(shots, max_frames)
    frames = extract_frames(path, times, os.path.join(out, 'frames'))
    for f in frames:
        f['shot'] = next((s['index'] for s in shots if s['start'] <= f['time'] <= s['end']), None)
    durs = [s['duration'] for s in shots]
    res = {
        'source': source, 'video': v, 'cut_method': method, 'cuts': cuts, 'shots': shots,
        'shots_stats': stats(durs), 'pacing': pacing(durs),
        'cuts_per_minute': round(len(cuts) / (v['duration'] / 60), 1) if v['duration'] else 0,
        'motion_summary': ({m: mts.count(m) for m in dict.fromkeys(mts)} if mts else None),
        'keyframes': frames, 'contact_sheet': contact_sheet(os.path.join(out, 'frames'), len(frames), os.path.join(out, 'contact.jpg')),
        'palette': palette(path, times),
        'loudness': loudness(path) if v['has_audio'] else None,
        'transcript': segs, 'speech_rate': speech_rate(segs, lang),
    }
    json.dump(res, open(os.path.join(out, 'reference-analysis.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_md(res, os.path.join(out, 'reference-analysis.md'))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description='參考影片分析')
    ap.add_argument('source', help='本地影片路徑或網址')
    ap.add_argument('--out', default='ref')
    ap.add_argument('--threshold', type=float, default=0.3)
    ap.add_argument('--min-shot', type=float, default=0.8)
    ap.add_argument('--max-frames', type=int, default=24)
    ap.add_argument('--transcript', help='SRT／VTT 字幕檔（算語速）')
    ap.add_argument('--lang', default='zh')
    a = ap.parse_args(argv)
    r = analyze(a.source, a.out, a.threshold, a.min_shot, a.max_frames, a.transcript, a.lang)
    st = r['shots_stats']
    print(f"{r['video']['duration']:.1f} 秒、{st.get('count', 0)} 個鏡頭（{r['cut_method']}），平均 {st.get('mean', 0)} 秒，節奏：{PACING_ZH[r['pacing']]}")
    if r.get('speech_rate'):
        print(f"語速：{r['speech_rate']['value']} {r['speech_rate']['unit']}")
    if r.get('palette'):
        print('色盤：' + ' '.join(c['hex'] for c in r['palette']))
    print(f"輸出：{a.out}/reference-analysis.json、reference-analysis.md、contact.jpg、frames/（{len(r['keyframes'])} 張）")
    return 0


if __name__ == '__main__':
    sys.exit(main())
