#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Ported from OpenMontage (AGPL-3.0)
#   https://github.com/OpenMontageInc/OpenMontage @ 2e003e6  lib/variation_checker.py
# Modified by FW1201: storyboard.json fields, Chinese generic-phrase list, taste_profile and
#   delivery_promise checks, hero-element continuity, CLI with exit codes.
"""分鏡變化檢查：抓出會讓影片變成投影片的具體重複模式。是結構檢查，不是美感判斷。

檢查項目：
  1 景別過半相同            2 連續 3 幕以上同景別        3 靜態鏡頭超過 60%
  4 沒有任何高點（native_move）  5 高點和鄰幕同景別          6 visual_intent 用空話
  7 連續 3 次同一種轉場      8 鏡頭意圖不到一半           9 hero_elements 沒寫或沒在 hero_state 出現
  10 taste_profile：低資訊密度卻塞太多字            11 delivery_promise 沒寫或不是已知類型

用法：
  python variation_check.py storyboard.json [--json]   # 有違規時結束碼 1（--max-violations 可放寬）
"""
import argparse
import json
import sys
from collections import Counter

import sb_fields as F

GENERIC_EN = {
    'a person', 'a beautiful', 'modern', 'futuristic', 'cutting-edge', "in today's world", 'sleek design',
    'innovative', 'state-of-the-art', 'next-generation', 'revolutionary', 'a professional', 'dynamic',
    'vibrant', 'stunning', 'breathtaking', 'amazing', 'incredible', 'powerful', 'seamless', 'elegant solution',
}
GENERIC_ZH = {
    '精彩', '震撼', '酷炫', '炫酷', '高大上', '科技感', '未來感', '質感', '大氣', '絢麗', '華麗', '美觀',
    '豐富多彩', '生動有趣', '全方位', '打造', '賦能', '一站式', '極致', '完美', '吸睛', '專業感',
    '動態效果', '各種元素', '一些圖示', '相關圖片', '適當的', '漂亮',
}


def check(sb, max_violations=0):
    scenes = sb.get('scenes') or []
    v, tips = [], []
    if not scenes:
        return {'violations': ['沒有任何幕'], 'suggestions': [], 'pass': False}
    n = len(scenes)
    sizes = [F.shot_size(s) for s in scenes]

    if n >= 4:  # 1
        sz, c = Counter(sizes).most_common(1)[0]
        if c / n > 0.5:
            v.append(f'景別「{sz}」用了 {c}/{n} 幕（{c / n:.0%}）')
            tips.append('遠景定場、中景講解、特寫強調交替使用；關鍵結論給特寫。')

    run, longest, at = 1, 1, 0  # 2
    for i in range(1, n):
        run = run + 1 if sizes[i] == sizes[i - 1] and sizes[i] != 'unspecified' else 1
        if run > longest:
            longest, at = run, i
    if longest >= 3:
        v.append(f'連續 {longest} 幕同景別（到 {scenes[at].get("id")}）')

    static = sum(1 for s in scenes if not F.camera_moves(s))  # 3
    if n >= 4 and static / n > 0.6:
        v.append(f'{static}/{n} 幕是靜態或沒寫 camera；至少 40% 的幕要有運鏡')
        tips.append('推近＝強調、拉遠＝看全貌、平移＝下一步；從風格卡 camera_vocab 選。')

    heroes = [i for i, s in enumerate(scenes) if F.is_hero(s)]  # 4、5
    if n >= 4 and not heroes:
        v.append('沒有任何一幕放 native_move（原生招式），整支片沒有視覺高點')
        tips.append('情緒或概念高點那一幕放一個風格卡的原生招式。')
    for i in heroes:
        for j in (i - 1, i + 1):
            if 0 <= j < n and sizes[i] != 'unspecified' and sizes[i] == sizes[j] and len(heroes) <= n / 2:
                v.append(f'高點幕 {scenes[i].get("id")} 和鄰幕 {scenes[j].get("id")} 同景別，高點不夠突出')
                break

    gen = []  # 6
    for s in scenes:
        d = (s.get('visual_intent') or '') + ' ' + (s.get('key_motion') or '')
        hit = [p for p in GENERIC_ZH if p in d] + [p for p in GENERIC_EN if p in d.lower()]
        if hit:
            gen.append(f'{s.get("id")}（{"、".join(hit[:3])}）')
    if gen and len(gen) >= max(1, n * 0.3):
        v.append(f'{len(gen)}/{n} 幕的 visual_intent 用空話：{"；".join(gen)}')
        tips.append('把「科技感的動態效果」改成「三個介詞並排，『對』的箭頭由主語射向對象」這種看得到的描述。')

    trans = [F.transition_kind(s) for s in scenes[:-1]]  # 7
    run = 1
    for i in range(1, len(trans)):
        run = run + 1 if trans[i] == trans[i - 1] and trans[i] != 'unspecified' else 1
        if run == 3:
            v.append(f'連續 3 次同一種轉場「{trans[i]}」（到 {scenes[i].get("id")}）')
            tips.append('轉場混用：共享元素、平移、拉遠、風格卡轉場；整頁淡出最多一次。')
            break

    intent = sum(1 for s in scenes if F.has_intent(s))  # 8
    if n >= 4 and intent < n * 0.5:
        v.append(f'只有 {intent}/{n} 幕同時寫了 visual_intent 和 key_motion')

    he = sb.get('hero_elements') or []  # 9
    if not he:
        v.append('沒寫 hero_elements：要有 1–2 個元素從頭貫穿到尾')
    else:
        states = sum(1 for s in scenes if (s.get('hero_state') or '').strip())
        if states < n * 0.6:
            v.append(f'只有 {states}/{n} 幕寫了 hero_state，hero element 沒有貫穿')

    tp = sb.get('taste_profile') or {}  # 10
    dens = tp.get('information_density')
    if isinstance(dens, (int, float)):
        limit = 20 if dens <= 3 else 45 if dens <= 6 else 90
        crowded = [f'{s.get("id")}（{F.text_chars(s)} 字）' for s in scenes if F.text_chars(s) > limit]
        if crowded:
            v.append(f'taste_profile.information_density={dens}，每幕畫面字數上限約 {limit}，超過：{"、".join(crowded)}')
    elif 'taste_profile' not in sb:
        tips.append('加上 taste_profile（visual_variance／motion_intensity／information_density），見 references/taste-profile.md。')

    dp = sb.get('delivery_promise')  # 11
    if not dp:
        v.append('沒寫 delivery_promise（這支片承諾交付什麼）；見 references/taste-profile.md §3')
    elif dp not in F.DELIVERY_PROMISES:
        v.append(f'delivery_promise「{dp}」不是已知類型：{"、".join(F.DELIVERY_PROMISES)}')

    return {'violations': v, 'suggestions': tips, 'pass': len(v) <= max_violations}


def main(argv=None):
    ap = argparse.ArgumentParser(description='分鏡變化檢查')
    ap.add_argument('storyboard')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--max-violations', type=int, default=0)
    a = ap.parse_args(argv)
    res = check(F.load(a.storyboard), a.max_violations)
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        print(f"分鏡變化檢查：{len(res['violations'])} 項違規" + ('（通過）' if res['pass'] else ''))
        for x in res['violations']:
            print(f'  ✗ {x}')
        for x in dict.fromkeys(res['suggestions']):
            print(f'  → {x}')
    return 0 if res['pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
