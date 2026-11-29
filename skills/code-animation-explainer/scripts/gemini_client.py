#!/usr/bin/env python3
"""Gemini API 最小 client（google-genai SDK）。

用法：
  python3 skills/code-animation-explainer/scripts/gemini_client.py "用一句話解釋 GSAP timeline"
  python3 .../gemini_client.py --model gemini-2.5-pro "提示詞"

- API key 從環境變數或專案根目錄 .env 的 GEMINI_API_KEY 讀取；請勿寫進程式或貼到對話。
- 模型預設讀 GEMINI_MODEL，否則 gemini-2.5-flash。
"""
import argparse, os, sys


def load_env(path='.env'):
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"\''))


def client():
    load_env()
    key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if not key:
        sys.exit('找不到 GEMINI_API_KEY：請在 .env 加上 GEMINI_API_KEY=你的key')
    from google import genai
    return genai.Client(api_key=key)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('prompt')
    ap.add_argument('--model', default=None)
    a = ap.parse_args()
    load_env()
    model = a.model or os.environ.get('GEMINI_MODEL', 'gemini-2.5-flash')
    r = client().models.generate_content(model=model, contents=a.prompt)
    print(r.text)


if __name__ == '__main__':
    main()
