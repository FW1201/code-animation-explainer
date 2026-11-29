#!/usr/bin/env python3
"""掃描你的 Google 帳號能用哪些影片生成模型（Veo／Gemini）。只讀取、不生成、不花錢，也不會印出任何金鑰或權杖。

建議在 Google Cloud Shell 跑（已經登入）：打開 https://shell.cloud.google.com ，貼上：
  curl -sO https://raw.githubusercontent.com/FW1201/edu-motion-studio/main/skills/edu-motion-studio/scripts/google_video_scan.py
  python3 google_video_scan.py
或在自己的電腦：先 `gcloud auth login`，再 `python3 google_video_scan.py`。

選項：
  --project ID       只掃這個專案（預設：gcloud 目前專案＋你能看到的前 20 個專案）
  --region us-central1
  --api-key-env GEMINI_API_KEY   同時檢查 Gemini API（AI Studio key，從環境變數讀，不印出）
  --json             機器可讀

輸出的表格可以直接貼回對話，裡面沒有任何秘密。
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

CANDIDATES = [
    'veo-3.1-generate-001', 'veo-3.1-fast-generate-001', 'veo-3.1-lite-generate-001',
    'veo-3.1-generate-preview', 'veo-3.1-fast-generate-preview', 'veo-3.1-lite-generate-preview',
    'veo-3.0-generate-001', 'veo-3.0-fast-generate-001', 'veo-2.0-generate-001',
]


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def http(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read() or b'{}')
        except Exception:
            body = {}
        return e.code, body
    except Exception as e:
        return 0, {'error': {'message': str(e)}}


def scan_vertex(project_arg, region):
    out = {'ok': False, 'projects': []}
    if not shutil.which('gcloud'):
        out['error'] = '找不到 gcloud；請在 Cloud Shell 執行，或安裝 Google Cloud CLI'
        return out
    code, acct, _ = sh(['gcloud', 'config', 'get-value', 'account'])
    code, token, err = sh(['gcloud', 'auth', 'print-access-token'])
    if code or not token:
        out['error'] = '尚未登入：先執行 gcloud auth login'
        return out
    out['ok'] = True
    out['account'] = acct or '(未知)'
    if project_arg:
        projects = [project_arg]
    else:
        _, cur, _ = sh(['gcloud', 'config', 'get-value', 'project'])
        _, lst, _ = sh(['gcloud', 'projects', 'list', '--format=value(projectId)', '--limit=20'])
        projects = list(dict.fromkeys([p for p in [cur] + lst.splitlines() if p and p != '(unset)']))
    H = {'Authorization': f'Bearer {token}'}
    for p in projects:
        info = {'project': p, 'aiplatform_enabled': None, 'billing': None, 'models': {}}
        c, o, _ = sh(['gcloud', 'services', 'list', '--enabled', f'--project={p}', '--filter=config.name:aiplatform.googleapis.com',
                      '--format=value(config.name)'])
        info['aiplatform_enabled'] = (c == 0 and 'aiplatform' in o)
        c, o, _ = sh(['gcloud', 'billing', 'projects', 'describe', p, '--format=value(billingEnabled)'])
        info['billing'] = {'True': True, 'False': False}.get(o)
        if info['aiplatform_enabled']:
            for m in CANDIDATES:
                st, body = http(f'https://{region}-aiplatform.googleapis.com/v1beta1/publishers/google/models/{m}',
                                {**H, 'x-goog-user-project': p})
                if st == 200:
                    info['models'][m] = body.get('launchStage', 'available')
                elif st == 403:
                    info['models'][m] = 'no-permission'
        out['projects'].append(info)
    return out


REASONS = {
    'API_KEY_SERVICE_BLOCKED': '這把 key 有「API 限制」，沒有允許 Generative Language API：到 Google Cloud Console → API 和服務 → 憑證 → 這把 key → API 限制，改成「不限制」或勾選 Generative Language API；或直接在 AI Studio 重新建立一把 key',
    'API_KEY_INVALID': 'key 無效或已刪除：到 AI Studio 重新建立',
    'SERVICE_DISABLED': '這個專案沒有啟用 Generative Language API：到 Cloud Console 啟用它（或在 AI Studio 建立 key 會自動啟用）',
    'CREDENTIALS_MISSING': '請求沒有帶到 key：環境變數沒設，或雲端環境的 Network secret 沒有設在 generativelanguage.googleapis.com／x-goog-api-key',
}


def scan_gemini(env):
    key = os.environ.get(env)
    if not key:
        # 雲端環境的 Network secret 會由代理在送出時替換這個 header；本機沒有代理時會回 API_KEY_INVALID
        key = 'injected-by-proxy'
    models, page = [], ''
    while True:
        st, body = http('https://generativelanguage.googleapis.com/v1beta/models?pageSize=200' + (f'&pageToken={page}' if page else ''),
                        {'x-goog-api-key': key})
        if st != 200:
            err = body.get('error', {})
            reason = next((d.get('reason') for d in err.get('details', []) if d.get('reason')), err.get('status', ''))
            if key == 'injected-by-proxy' and reason == 'API_KEY_INVALID':
                return {'ok': False, 'error': f'沒有設定環境變數 {env}，也沒有雲端環境代理替換 key'}
            return {'ok': False, 'error': f'HTTP {st} {reason}：{REASONS.get(reason, err.get("message", "")[:160])}'}
        for m in body.get('models', []):
            name = m.get('name', '').split('/')[-1]
            meth = m.get('supportedGenerationMethods', [])
            if 'veo' in name or 'predictLongRunning' in meth or 'video' in name.lower() or 'omni' in name.lower():
                models.append({'model': name, 'methods': meth, 'display': m.get('displayName')})
        page = body.get('nextPageToken')
        if not page:
            break
    return {'ok': True, 'models': models}


def main():
    ap = argparse.ArgumentParser(description='掃描可用的 Google 影片生成模型（唯讀）')
    ap.add_argument('--project')
    ap.add_argument('--region', default='us-central1')
    ap.add_argument('--api-key-env', default='GEMINI_API_KEY')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    res = {'vertex': scan_vertex(a.project, a.region), 'gemini_api': scan_gemini(a.api_key_env)}
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return
    v = res['vertex']
    print('== Vertex AI（GCP 專案）==')
    if not v['ok']:
        print('  ' + v['error'])
    else:
        print(f"  帳號：{v['account']}")
        if not v['projects']:
            print('  沒有看到任何專案：確認已 gcloud auth login，或用 --project 指定專案 ID')
        for p in v['projects']:
            bill = {True: '已啟用', False: '未啟用', None: '未知'}[p['billing']]
            print(f"  專案 {p['project']}：Vertex AI API {'已啟用' if p['aiplatform_enabled'] else '未啟用'}，帳單 {bill}")
            for m, s in p['models'].items():
                print(f'    ✓ {m}  ({s})')
            if p['aiplatform_enabled'] and not p['models']:
                print('    （沒有找到可用的 Veo 模型）')
    g = res['gemini_api']
    print('== Gemini API（AI Studio key）==')
    if not g['ok']:
        print('  ' + g['error'])
    else:
        for m in g['models']:
            print(f"  ✓ {m['model']}  {m['display'] or ''}  {','.join(m['methods'])}")
        if not g['models']:
            print('  （這把 key 沒有影片模型）')
    print('\n把上面整段貼回對話即可（沒有包含任何金鑰）。')


if __name__ == '__main__':
    main()
