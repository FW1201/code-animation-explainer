#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Delivery-promise types ported from OpenMontage (AGPL-3.0)
#   https://github.com/OpenMontageInc/OpenMontage @ 2e003e6  lib/delivery_promise.py
# Modified by FW1201: rewritten as storyboard.json field readers for slideshow_risk.py / variation_check.py.
"""讀 storyboard.json 分鏡卡欄位的共用函式（slideshow_risk.py、variation_check.py 都用它）。

分鏡卡欄位對照（OpenMontage scene_plan → 本 skill storyboard.json）：
  shot_language.shot_size        → shot（全景／中景／近景／特寫…，取第一個景別詞）
  shot_language.camera_movement  → camera（空白、靜止、固定 = static）
  shot_intent                    → visual_intent（＋ key_motion）
  information_role               → task（定義／步驟／比較／因果／分類／問題→解答）
  narrative_role                 → role（引起動機／建立概念…）
  hero_moment                    → native_move（風格卡原生招式）或 hero_moment: true
  type（text_card…）             → 由 on_screen、assets、key_motion 推斷「文字為主」
  description                    → visual_intent
"""
import json
import re

SHOT_SIZES = [  # 由大到小；先比對長的詞
    ('大遠景', 'EWS'), ('遠景', 'WS'), ('全景', 'FS'), ('中景', 'MS'), ('中近景', 'MCU'),
    ('近景', 'CU'), ('大特寫', 'ECU'), ('特寫', 'CU+'),
]
EN_SIZES = {'ews': 'EWS', 'ws': 'WS', 'wide': 'WS', 'fs': 'FS', 'full': 'FS', 'ms': 'MS', 'medium': 'MS',
            'mcu': 'MCU', 'cu': 'CU', 'close': 'CU', 'ecu': 'ECU'}
STATIC_WORDS = re.compile(r'^\s*$|靜止|固定|不動|定格|停住|static|locked|none|^無$', re.I)
TEXT_KINDS = {'title', 'card', 'quote', 'list', 'bullet', 'text', 'caption'}

# 交付承諾（移植自 OpenMontage delivery_promise.py）：在分鏡階段鎖定，後面做不到要停下來問，不可默默降級。
DELIVERY_PROMISES = {
    'teacher_explainer': '老師講解：概念用畫面演出來，配音帶著走',
    'motion_led': '動態主導：畫面運動本身就是內容',
    'data_explainer': '資料敘事：數字有出處、圖表會動',
    'screen_demo': '操作示範：真實介面、游標、步驟對齊旁白',
    'source_led': '素材主導：真實照片／影片片段為主',
    'interactive': '互動教材：學生自己操作變因',
    'hybrid': '混合：寫清楚哪幾幕是哪一種',
}


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def shot_size(sc):
    s = (sc.get('shot') or '').strip()
    if not s:
        return 'unspecified'
    for zh, code in SHOT_SIZES:
        if zh in s:
            return code
    m = re.match(r'[A-Za-z]+', s)
    if m and m.group(0).lower() in EN_SIZES:
        return EN_SIZES[m.group(0).lower()]
    return s.split()[0][:6]


def camera_moves(sc):
    cam = sc.get('camera')
    if cam is None:
        return None  # 沒寫
    return not STATIC_WORDS.search(cam.strip()) if cam.strip() else False


def has_intent(sc):
    return bool((sc.get('visual_intent') or '').strip() and (sc.get('key_motion') or '').strip())


def is_hero(sc):
    return bool(sc.get('hero_moment') or (sc.get('native_move') or '').strip())


def text_chars(sc):
    return sum(len(re.sub(r'\s', '', o.get('text', ''))) for o in sc.get('on_screen') or [])


def is_text_first(sc):
    """文字為主的幕：字卡為主、沒有素材、沒有 hero 狀態或關鍵動作在做事。"""
    items = sc.get('on_screen') or []
    kinds = {o.get('kind', 'text') for o in items}
    texty = bool(items) and kinds <= TEXT_KINDS
    visual = bool(sc.get('assets')) or bool((sc.get('hero_state') or '').strip())
    motion = bool((sc.get('key_motion') or '').strip())
    many_words = text_chars(sc) >= 30
    comp = sc.get('composition') or ''
    bullets = bool(re.search(r'條列|bullet|清單式|三點', comp))
    return (texty and not visual and not motion) or (many_words and not visual) or bullets


def transition_kind(sc):
    t = (sc.get('transition_out') or '').strip()
    if not t:
        return 'unspecified'
    return re.split(r'[：:，,（(]', t)[0][:8]


def layout_key(sc):
    """版面骨架的粗略指紋：構圖描述去掉數字後的前 12 字。"""
    c = re.sub(r'[\d%.\s–\-~×x]+', '', sc.get('composition') or '')
    return c[:12] or 'unspecified'
