#!/usr/bin/env python3
"""Gemini Omni 影片素材生成（Interactions API）。會花錢：預設只估價，加 --yes 才真的生成。

  python scripts/omni_gen.py "純白背景，藍色圓點從左平移到右" --seconds 3 --out assets/clips/dot.mp4
  python scripts/omni_gen.py --prompt-file prompt.txt --style neon-circuit --out clip.mp4 --yes

流程：
  1. 組提示詞（秒數、畫面比例、風格卡的色盤與禁忌會附在後面）；
  2. 查快取：同一個模型＋同一段提示詞生成過，直接複製，不再花錢；
  3. 沒有 --yes：印出提示詞與估計用量後結束（估價關卡）；
  4. --yes：送 1 次、不自動重試；存 mp4，並在輸出資料夾的 omni_log.jsonl 記下提示詞、用量與 interaction id。

金鑰：GEMINI_API_KEY（keys.py 的讀取順序；AQ. 或 AIza 開頭都可以），只放在 x-goog-api-key header，不印出。
雲端環境沒有設環境變數時不帶 header，由代理補上 Network secret。

實測（2026-11，gemini-omni-1.2-flash）：要 2 秒回 3.03 秒、1280×720、24fps、H.264＋AAC，
影片輸出約 17,400 tokens（約 5,800 tokens／秒），同步回傳約 20 秒。
Omni 只接受 Interactions API；用 generateContent 會回 400「only supports Interactions API」。
"""
import argparse
import base64
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import keys  # noqa: E402

ENDPOINT = 'https://generativelanguage.googleapis.com/v1beta/interactions'
DEFAULT_MODEL = 'gemini-omni-1.2-flash'
TOKENS_PER_SEC = 5800          # 實測值，用來估價；實際以回傳的 usage 為準
STYLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'styles')


def cache_dir():
    return os.environ.get('OMNI_CACHE') or os.path.join(os.path.expanduser('~'), '.cache', 'edu-motion-studio', 'omni')


def style_hint(style_id):
    """風格卡 → 一段附在提示詞後面的畫面規範（色盤、特徵、禁忌）。"""
    path = os.path.join(STYLES, style_id + '.json')
    if not os.path.exists(path):
        raise SystemExit(f'找不到風格卡 {style_id}；可用的見 python scripts/style_apply.py --list')
    card = json.load(open(path, encoding='utf-8'))
    col = card.get('color', {})
    palette = '、'.join(f'{k} {v}' for k, v in col.items() if k in ('bg', 'surface', 'ink', 'primary', 'accent') and v)
    parts = [f"風格：{card.get('name', style_id)}"]
    if card.get('essence'):
        parts.append('特徵：' + '；'.join(card['essence']))
    if palette:
        parts.append('只用這些顏色：' + palette)
    if card.get('dont'):
        parts.append('不要：' + '、'.join(card['dont']))
    return '。'.join(parts) + '。'


def build_prompt(prompt, seconds=None, aspect=None, style=None):
    out = prompt.strip()
    spec = []
    if seconds:
        spec.append(f'長度約 {seconds:g} 秒')
    if aspect:
        spec.append(f'畫面比例 {aspect}')
    if spec:
        out += '\n' + '，'.join(spec) + '。'
    if style:
        out += '\n' + style_hint(style)
    return out


def cache_key(model, prompt):
    return hashlib.sha256(f'{model}\n{prompt}'.encode('utf-8')).hexdigest()[:24]


def estimate(seconds):
    return int(round((seconds or 4) * TOKENS_PER_SEC))


def extract_video(resp):
    """從 Interactions 回應找出第一段影片，回傳 (bytes, mime)；找不到就丟出含文字輸出的錯誤。"""
    texts = []
    for step in resp.get('steps', []) or []:
        for c in step.get('content', []) or []:
            if c.get('type') == 'video' and c.get('data'):
                return base64.b64decode(c['data']), c.get('mime_type', 'video/mp4')
            if c.get('type') == 'text' and c.get('text'):
                texts.append(c['text'])
    for o in resp.get('outputs', []) or []:            # 另一種回應形狀
        if o.get('type') == 'video' and o.get('data'):
            return base64.b64decode(o['data']), o.get('mime_type', 'video/mp4')
    raise ValueError('回應裡沒有影片' + (f"；模型回覆文字：{' '.join(texts)[:300]}" if texts else f"（status={resp.get('status')}）"))


def explain_error(status, body):
    err = body.get('error', {}) if isinstance(body, dict) else {}
    reason = next((d.get('reason') for d in err.get('details', []) if d.get('reason')), err.get('status', ''))
    msg = err.get('message', '')
    hint = keys.GEMINI_REASONS.get(reason, '')
    if status == 404:
        hint = '這把 key 看不到這個模型：確認專案已開帳單（AI Studio → Billing，Tier 1 以上），或用 google_video_scan.py 看可用的 Omni 模型'
    elif status == 429:
        hint = '超過配額或速率限制：稍後再試，或到 https://aistudio.google.com/rate-limit 查看'
    return f'HTTP {status} {reason}：{hint or msg[:300]}'


def call(model, prompt, key):
    body = {'model': model, 'input': prompt, 'response_modalities': ['video']}
    headers = {'Content-Type': 'application/json', **({'x-goog-api-key': key} if key else {})}
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode('utf-8'), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b'{}')
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {'error': {'message': str(e)}}


def probe(path):
    if not shutil.which('ffprobe'):
        return {}
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height,r_frame_rate:format=duration', '-of', 'json', path], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
        s = (d.get('streams') or [{}])[0]
        return {'duration': round(float(d['format']['duration']), 2), 'width': s.get('width'), 'height': s.get('height'),
                'fps': s.get('r_frame_rate')}
    except Exception:
        return {}


def log(out, rec):
    path = os.path.join(os.path.dirname(os.path.abspath(out)), 'omni_log.jsonl')
    with open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    return path


def main():
    ap = argparse.ArgumentParser(description='Gemini Omni 影片素材生成（預設只估價，--yes 才生成）')
    ap.add_argument('prompt', nargs='?')
    ap.add_argument('--prompt-file')
    ap.add_argument('--out', required=True, help='輸出 mp4 路徑')
    ap.add_argument('--seconds', type=float, help='想要的長度（寫進提示詞；模型可能多給約 1 秒）')
    ap.add_argument('--aspect', help='畫面比例，例如 16:9、9:16（寫進提示詞）')
    ap.add_argument('--style', help='風格卡 id，把色盤、特徵與禁忌附在提示詞後面')
    ap.add_argument('--model', default=DEFAULT_MODEL)
    ap.add_argument('--price-per-mtok', type=float, help='影片輸出每百萬 tokens 的美元單價（查 AI Studio 價目後填，用來估價）')
    ap.add_argument('--yes', action='store_true', help='同意花費，真的送出生成')
    ap.add_argument('--no-cache', action='store_true')
    ap.add_argument('--api-key-env', default='GEMINI_API_KEY')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    raw = open(a.prompt_file, encoding='utf-8').read() if a.prompt_file else a.prompt
    if not raw or not raw.strip():
        ap.error('需要提示詞（直接寫在指令後面，或用 --prompt-file）')
    prompt = build_prompt(raw, a.seconds, a.aspect, a.style)
    ck = cache_key(a.model, prompt)
    cached = os.path.join(cache_dir(), ck + '.mp4')
    est = estimate(a.seconds)
    cost = round(est / 1e6 * a.price_per_mtok, 4) if a.price_per_mtok else None
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    rec = {'time': datetime.datetime.now().isoformat(timespec='seconds'), 'model': a.model, 'prompt': prompt,
           'cache_key': ck, 'out': a.out, 'est_output_tokens': est, 'est_usd': cost}

    if not a.no_cache and os.path.exists(cached):
        shutil.copyfile(cached, a.out)
        rec.update(status='cached', usd=0, video=probe(a.out))
        log(a.out, rec)
        print(json.dumps(rec, ensure_ascii=False, indent=1) if a.json else f'快取命中（不花錢）：{a.out}  {rec["video"]}')
        return 0

    if not a.yes:
        rec['status'] = 'estimate'
        if a.json:
            print(json.dumps(rec, ensure_ascii=False, indent=1))
        else:
            print(f'模型：{a.model}\n提示詞：\n{prompt}\n')
            print(f'估計影片輸出約 {est:,} tokens（約 {TOKENS_PER_SEC:,} tokens／秒的實測值）；'
                  + (f'約 US${cost}' if cost is not None else '金額請對照 AI Studio 價目，或加 --price-per-mtok 估算'))
            print('這一步沒有送出。使用者同意後加 --yes 生成（只送 1 次，不自動重試）。')
        return 0

    key = keys.get(a.api_key_env)
    status, body = call(a.model, prompt, key)
    if status != 200:
        rec.update(status='error', http=status, error=explain_error(status, body))
        log(a.out, rec)
        print(rec['error'], file=sys.stderr)
        return 1
    try:
        data, mime = extract_video(body)
    except ValueError as e:
        rec.update(status='no-video', http=status, interaction=body.get('id'), usage=body.get('usage'), error=str(e))
        log(a.out, rec)
        print(str(e), file=sys.stderr)
        return 1
    open(a.out, 'wb').write(data)
    if not a.no_cache:
        os.makedirs(cache_dir(), exist_ok=True)
        shutil.copyfile(a.out, cached)
    usage = body.get('usage', {})
    rec.update(status='ok', mime=mime, bytes=len(data), interaction=body.get('id'), usage=usage, video=probe(a.out))
    if a.price_per_mtok:
        rec['usd'] = round(usage.get('total_output_tokens', 0) / 1e6 * a.price_per_mtok, 4)
    lp = log(a.out, rec)
    if a.json:
        print(json.dumps(rec, ensure_ascii=False, indent=1))
    else:
        print(f"已生成：{a.out}  {rec['video']}  輸出 {usage.get('total_output_tokens', '?')} tokens"
              + (f"，約 US${rec['usd']}" if 'usd' in rec else '') + f'\n紀錄：{lp}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
