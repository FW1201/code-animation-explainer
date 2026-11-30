#!/usr/bin/env python3
"""API 金鑰設定精靈：開網頁拿 key → 在終端機貼上（不會顯示、不會進對話）→ 立刻驗證 → 存好。

用法（在你自己的終端機執行，不要在對話裡貼 key）：
  python setup_keys.py              # 依序問要設哪些服務
  python setup_keys.py gemini       # 只設 Gemini（Omni 影片生成）
  python setup_keys.py elevenlabs   # 只設 ElevenLabs（API 路線配音；用連接器的人不需要）
  python setup_keys.py --check      # 只檢查已設定的 key 能不能用（不會印出 key）

存在哪裡（之後所有腳本都會自動讀）：
  預設 ~/.config/edu-motion-studio/.env（所有專案共用，權限 600）
  --project 改存目前資料夾的 .env，並確認 .gitignore 有擋住它

讀取順序（keys.py）：環境變數 → 目前資料夾 .env → ~/.config/edu-motion-studio/.env
雲端環境（claude.ai/code）不用這支：在環境設定的 Network secrets 加 key，見 references/api-keys.md。
"""
import argparse
import getpass
import os
import stat
import sys
import webbrowser

import keys

SERVICES = {
    'gemini': {
        'env': 'GEMINI_API_KEY', 'name': 'Gemini API（Omni 影片生成）',
        'url': 'https://aistudio.google.com/apikey',
        'steps': ['用 Google 帳號登入 AI Studio', '按「Create API key」（建在新專案或既有專案都可以）',
                  'Omni 影片生成要付費：到 AI Studio 的 Billing 替這個專案開啟帳單（Tier 1）', '複製 key，回到這個視窗貼上'],
    },
    'elevenlabs': {
        'env': 'ELEVENLABS_API_KEY', 'name': 'ElevenLabs（API 路線配音）',
        'url': 'https://elevenlabs.io/app/settings/api-keys',
        'steps': ['登入 ElevenLabs', '按「Create API key」，權限至少勾 Text to Speech', '複製 key，回到這個視窗貼上',
                  '（只用 Claude 的 ElevenLabs 連接器配音的人，不需要設這個）'],
    },
}


def save(path, env, value):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    lines = []
    if os.path.exists(path):
        lines = [l for l in open(path, encoding='utf-8').read().splitlines() if not l.startswith(env + '=')]
    lines.append(f'{env}={value}')
    open(path, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)


def guard_gitignore(folder):
    gi = os.path.join(folder, '.gitignore')
    txt = open(gi, encoding='utf-8').read() if os.path.exists(gi) else ''
    if not any(l.strip() in ('.env', '/.env', '*.env') for l in txt.splitlines()):
        open(gi, 'a', encoding='utf-8').write(('\n' if txt and not txt.endswith('\n') else '') + '.env\n')
        print('  已把 .env 加進 .gitignore（key 不會被 commit）')


def setup(sid, project, no_browser):
    s = SERVICES[sid]
    print(f'\n── {s["name"]} ──')
    for i, st in enumerate(s['steps'], 1):
        print(f'  {i}. {st}')
    print(f'  網址：{s["url"]}')
    if not no_browser:
        try:
            webbrowser.open(s['url'])
        except Exception:
            pass
    for attempt in range(3):
        v = getpass.getpass('  貼上 key 後按 Enter（畫面不會顯示；直接按 Enter 略過）：').strip()
        if not v:
            print('  略過')
            return False
        ok, msg = keys.verify(sid, v)
        print(('  ✓ ' if ok else '  ✗ ') + msg)
        if ok:
            path = os.path.abspath('.env') if project else keys.USER_ENV
            save(path, s['env'], v)
            if project:
                guard_gitignore(os.getcwd())
            print(f'  已存到 {path}（只有你的帳號能讀）')
            return True
        if attempt < 2:
            print('  照上面的說明修好後再貼一次。')
    return False


def main():
    ap = argparse.ArgumentParser(description='API 金鑰設定精靈')
    ap.add_argument('service', nargs='?', choices=sorted(SERVICES))
    ap.add_argument('--project', action='store_true', help='存在目前資料夾的 .env（預設存在使用者設定，所有專案共用）')
    ap.add_argument('--check', action='store_true', help='只檢查已設定的 key')
    ap.add_argument('--no-browser', action='store_true')
    a = ap.parse_args()
    targets = [a.service] if a.service else list(SERVICES)
    if a.check:
        bad = 0
        for sid in targets:
            v, where = keys.get(SERVICES[sid]['env'], with_source=True)
            if not v and sid == 'gemini':   # 雲端環境：key 由代理注入，看不到值但可以測
                shown = False
                for label, fn in (('Gemini API', keys.gemini_models), ('Vertex express', keys.vertex_express)):
                    ok, msg, _ = fn(None)
                    if 'CREDENTIALS_MISSING' in msg or 'unregistered' in msg or 'ACCESS_DENIED' in msg:   # 沒有帶 key 時 Google 回這幾種
                        continue
                    shown = True
                    print(f'{"✓" if ok else "✗"} {label}（雲端環境 Network secret）：{msg}')
                    if ok:
                        break
                else:
                    bad += shown
                if shown:
                    continue
            if not v:
                print(f'－ {SERVICES[sid]["name"]}：沒有設定（python setup_keys.py {sid}）')
                continue
            ok, msg = keys.verify(sid, v)
            bad += not ok
            print(f'{"✓" if ok else "✗"} {SERVICES[sid]["name"]}（來自 {where}）：{msg}')
        sys.exit(1 if bad else 0)
    if not sys.stdin.isatty():
        sys.exit('這支要在你自己的終端機執行（需要輸入 key）；請不要把 key 貼進 Claude 的對話。')
    for sid in targets:
        setup(sid, a.project, a.no_browser)
    print('\n完成。之後可以用 python setup_keys.py --check 檢查。')


if __name__ == '__main__':
    main()
