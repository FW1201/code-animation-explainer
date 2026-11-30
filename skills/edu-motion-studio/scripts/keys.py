#!/usr/bin/env python3
"""共用的 API 金鑰讀取與驗證（setup_keys.py、tts_elevenlabs.py、google_video_scan.py、omni_gen.py 都用它）。

讀取順序：環境變數 → 目前資料夾 .env → ~/.config/edu-motion-studio/.env
驗證只做唯讀呼叫（列出模型／使用者資訊），不產生任何費用；錯誤翻成中文、附修法。
金鑰只放在 header，不出現在網址、不印出來。
"""
import json
import os
import urllib.error
import urllib.request

USER_ENV = os.path.join(os.path.expanduser('~'), '.config', 'edu-motion-studio', '.env')


def _read_env(path, name):
    if not os.path.exists(path):
        return None
    for line in open(path, encoding='utf-8'):
        k, _, v = line.strip().partition('=')
        if k == name and v:
            return v.strip().strip('"').strip("'")
    return None


def get(name, with_source=False):
    for src, val in (('環境變數', os.environ.get(name)), ('.env', _read_env('.env', name)), (USER_ENV, _read_env(USER_ENV, name))):
        if val:
            return (val, src) if with_source else val
    return (None, None) if with_source else None


def _call(url, headers):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b'{}')
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {'error': {'message': str(e)}}


GEMINI_REASONS = {
    'API_KEY_SERVICE_BLOCKED': '這把 key 有「API 限制」，不允許 Gemini API。最快：到 AI Studio 重新建立一把 key（https://aistudio.google.com/apikey）；'
                               '或到 Cloud Console → API 和服務 → 憑證 → 這把 key → API 限制，勾選 Generative Language API',
    'API_KEY_INVALID': 'key 打錯或已刪除：重新複製一次，或在 AI Studio 建新的',
    'SERVICE_DISABLED': '這個專案沒有啟用這個 API：AI Studio 建的 key 送到 Gemini API 會自動啟用；Cloud Console 建的 key 要到 API 程式庫啟用'
                        '（Gemini API＝Generative Language API；送到 aiplatform.googleapis.com 時是 Vertex AI API）',
    'CREDENTIALS_MISSING': '請求沒有帶到 key：雲端環境的 Network secret 要把 Header 設成 x-goog-api-key（不是 Authorization）；本機請跑 setup_keys.py gemini',
    'PERMISSION_DENIED': 'key 所屬專案沒有權限：確認專案沒被停用、帳單正常',
    'ACCESS_DENIED': '送到 Google 的 key 是空的、是只能用 Vertex AI 的 key，或這個專案不能用 Gemini API。雲端環境最常見：Network secret 的值是空的（改 Header 時值常被清掉，要重新貼一次 key）。其他可能：① 到 https://console.cloud.google.com/apis/library/generativelanguage.googleapis.com 確認已「啟用」（選對專案）；'
                     '② 學校或公司的 Google Workspace 帳號常被管理員關閉 Gemini API，改用個人 Gmail 在 AI Studio 建 key；③ 確認 AI Studio 能在你所在地區使用',
}


OMNI_MODELS = ['gemini-omni-1.2-flash', 'gemini-omni-1.1-flash', 'gemini-omni-flash-preview']


def gemini_models(key):
    """回傳 (ok, 訊息, Omni 影片模型清單)。key=None：不帶 header（雲端環境由代理自動補上 Network secret）"""
    models, page = [], ''
    while True:
        st, body = _call('https://generativelanguage.googleapis.com/v1beta/models?pageSize=200' + (f'&pageToken={page}' if page else ''),
                         {'x-goog-api-key': key} if key else {})
        if st != 200:
            err = body.get('error', {})
            reason = next((d.get('reason') for d in err.get('details', []) if d.get('reason')), err.get('status', ''))
            return False, f'HTTP {st} {reason}：{GEMINI_REASONS.get(reason, err.get("message", "")[:160])}', []
        for m in body.get('models', []):
            name = m.get('name', '').split('/')[-1]
            if 'omni' in name.lower():
                models.append({'model': name, 'display': m.get('displayName'), 'methods': m.get('supportedGenerationMethods', [])})
        page = body.get('nextPageToken')
        if not page:
            break
    if not models:
        return True, 'key 可以用，但這個專案看不到 Omni 影片模型（要在 AI Studio 開帳單，Tier 1 以上）', []
    return True, 'key 可以用；Omni 影片模型：' + '、'.join(m['model'] for m in models) + '（omni_gen.py 透過 Interactions API 生成）', models


def _post(url, headers, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={**headers, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b'{}')
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {'error': {'message': str(e)}}


def vertex_express(key):
    """Vertex AI express mode：用免費的 countTokens 驗證 key。Omni 影片生成走 Gemini API，這只用來判斷 key 能不能用在 Vertex。"""
    H = {'x-goog-api-key': key} if key else {}
    st, body = _post('https://aiplatform.googleapis.com/v1/publishers/google/models/gemini-2.5-flash:countTokens', H,
                     {'contents': [{'role': 'user', 'parts': [{'text': '測試'}]}]})
    if st != 200:
        err = body.get('error', {})
        reason = next((d.get('reason') for d in err.get('details', []) if d.get('reason')), err.get('status', ''))
        hint = {'SERVICE_DISABLED': '這把 key 所屬的專案沒有啟用 Vertex AI API：到 https://console.cloud.google.com/apis/library/aiplatform.googleapis.com 選對專案後按「啟用」（約 1–5 分鐘生效）；或改用 AI Studio 建的 key（Omni 影片生成走 Gemini API）'}.get(reason)
        return False, f'Vertex express：HTTP {st} {reason}：{hint or GEMINI_REASONS.get(reason, err.get("message", "")[:160])}', []
    return True, 'Vertex express key 可以用；但這把 key 不能用 Gemini API，Omni 影片生成（omni_gen.py）用不了', []


def gemini_check(key):
    """先試 Gemini API（AI Studio 的 key，AIza 與新版 AQ. 開頭都是）；AQ. 開頭又失敗時再試 Vertex express。"""
    ok, msg, models = gemini_models(key)
    if ok or not (key and key.startswith('AQ.')):
        return ok, msg, models
    vok, vmsg, _ = vertex_express(key)
    return (False, vmsg, []) if vok else (False, f'Gemini API：{msg}；{vmsg}', [])


def verify(service, key):
    if service == 'gemini':
        ok, msg, _ = gemini_check(key)
        return ok, msg
    if service == 'elevenlabs':
        st, body = _call('https://api.elevenlabs.io/v1/user/subscription', {'xi-api-key': key})
        if st == 200:
            left = body.get('character_limit', 0) - body.get('character_count', 0)
            return True, f'key 可以用；本月剩餘約 {left:,} 字元額度（{body.get("tier", "")}）'
        if st == 401:
            return False, 'key 無效，或沒有勾「User」讀取權限（不影響配音；可改用 --check 以外的實際配音測試）'
        return False, f'HTTP {st}：{str(body)[:160]}'
    return False, f'不認得的服務 {service}'
