#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Ported from OpenMontage (AGPL-3.0)
#   https://github.com/OpenMontageInc/OpenMontage @ 2e003e6  lib/slideshow_risk.py
# Modified by FW1201: reads this skill's storyboard.json storyboard-card fields (see sb_fields.py),
#   Chinese report, CLI with exit codes, cinematic check keyed on style id.
"""反投影片評分器：在寫任何動畫程式之前，用分鏡卡判斷這支片會不會變成「帶配音的 PPT」。

六個維度各 0–5 分（越低越好）：
  repetition          景別、版面、轉場一直重複
  decorative_visuals  幕沒有說明「教什麼」（沒有 task 也沒有 role 也沒有 visual_intent）
  weak_motion         有運鏡但沒有理由（camera 有動、卻沒有 visual_intent＋key_motion）
  weak_shot_intent    visual_intent＋key_motion 覆蓋率低
  typography_overreliance  文字為主的幕太多
  unsupported_cinematic_claims  風格號稱電影感，結構卻撐不起來

判定：平均 < 2.0 strong、< 3.0 acceptable（可以進方向板）、< 4.0 revise、≥ 4.0 fail。
另外，任一維度 ≥ 4.5 時至少判 revise（平均分會把單一致命問題稀釋掉）。

用法：
  python slideshow_risk.py storyboard.json            # 印出報告；revise／fail 時結束碼 1
  python slideshow_risk.py storyboard.json --json     # 機器可讀
  python slideshow_risk.py storyboard.json --max 2.5  # 自訂門檻
"""
import argparse
import json
import sys
from collections import Counter

import sb_fields as F

NAMES = {
    'repetition': '重複',
    'decorative_visuals': '裝飾性畫面',
    'weak_motion': '沒有理由的運動',
    'weak_shot_intent': '鏡頭意圖不足',
    'typography_overreliance': '文字為主',
    'unsupported_cinematic_claims': '電影感撐不起來',
}


def verdict(avg):
    return 'strong' if avg < 2.0 else 'acceptable' if avg < 3.0 else 'revise' if avg < 4.0 else 'fail'


def score(sb):
    scenes = sb.get('scenes') or []
    if not scenes:
        return {'average': 5.0, 'verdict': 'fail', 'dimensions': {}, 'scenes': 0}
    dims = {
        'repetition': _repetition(scenes),
        'decorative_visuals': _decorative(scenes),
        'weak_motion': _weak_motion(scenes),
        'weak_shot_intent': _weak_intent(scenes),
        'typography_overreliance': _typography(scenes),
        'unsupported_cinematic_claims': _cinematic(scenes, sb.get('style') or ''),
    }
    avg = round(sum(d['score'] for d in dims.values()) / len(dims), 2)
    worst = max(dims, key=lambda k: dims[k]['score'])
    v = verdict(avg)
    if dims[worst]['score'] >= 4.5 and v in ('strong', 'acceptable'):
        v = 'revise'
    return {'average': avg, 'verdict': v, 'dimensions': dims, 'scenes': len(scenes), 'worst': worst}


def _repetition(scenes):
    if len(scenes) < 3:
        return {'score': 0.0, 'reason': '幕數太少，不評重複', 'scenes': []}
    n = len(scenes)
    score, why, bad = 0.0, [], []
    sizes = [F.shot_size(s) for s in scenes]
    sz, c = Counter(sizes).most_common(1)[0]
    if c / n > 0.6:
        score += 1.5
        why.append(f'景別「{sz}」佔 {c}/{n} 幕')
        bad += [s.get('id') for s, x in zip(scenes, sizes) if x == sz]
    layouts = [F.layout_key(s) for s in scenes]
    if len(set(layouts)) / n < 0.6:
        score += 1.5
        why.append(f'版面描述只有 {len(set(layouts))}/{n} 種')
    trans = [F.transition_kind(s) for s in scenes[:-1]]
    if trans:
        tk, tc = Counter(trans).most_common(1)[0]
        if tc / len(trans) > 0.7:
            score += 2.0
            why.append(f'轉場「{tk}」佔 {tc}/{len(trans)} 次')
    return {'score': min(5.0, score), 'reason': '；'.join(why) or '變化足夠', 'scenes': sorted(set(filter(None, bad)))}


def _decorative(scenes):
    bad = [s.get('id') for s in scenes
           if not (s.get('task') or '').strip() and not (s.get('role') or '').strip() and not (s.get('visual_intent') or '').strip()]
    r = len(bad) / len(scenes)
    reason = (f'{len(bad)}/{len(scenes)} 幕沒寫 task、role、visual_intent（不知道在教什麼）' if bad else '每一幕都說得出在教什麼')
    return {'score': round(min(5.0, r * 5.0), 1), 'reason': reason, 'scenes': bad}


def _weak_motion(scenes):
    moving = [s for s in scenes if F.camera_moves(s)]
    if not moving:
        return {'score': 1.5, 'reason': '整支片沒有運鏡（靜態風格可以接受，但要靠畫面內的運動撐住）', 'scenes': []}
    bad = [s.get('id') for s in moving if not F.has_intent(s)]
    r = len(bad) / len(moving)
    reason = f'{len(bad)}/{len(moving)} 個運鏡沒有 visual_intent＋key_motion 撐著' if bad else '運鏡都有理由'
    return {'score': round(min(5.0, r * 4.0), 1), 'reason': reason, 'scenes': bad}


def _weak_intent(scenes):
    bad = [s.get('id') for s in scenes if not F.has_intent(s)]
    ok = len(scenes) - len(bad)
    r = ok / len(scenes)
    reason = (f'只有 {ok}/{len(scenes)} 幕同時寫了 visual_intent 和 key_motion' if r < 0.6 else
              f'{ok}/{len(scenes)} 幕有鏡頭意圖')
    return {'score': round(min(5.0, (1 - r) * 5.0), 1), 'reason': reason, 'scenes': bad}


def _typography(scenes):
    bad = [s.get('id') for s in scenes if F.is_text_first(s)]
    r = len(bad) / len(scenes)
    if r > 0.6:
        sc, why = 4.0, f'{len(bad)}/{len(scenes)} 幕以文字為主，看起來就是會動的投影片'
    elif r > 0.4:
        sc, why = 2.5, f'{len(bad)}/{len(scenes)} 幕以文字為主，換幾幕成用畫面演'
    elif r > 0.2:
        sc, why = 1.0, '文字和畫面大致平衡'
    else:
        sc, why = 0.0, '畫面優先'
    return {'score': sc, 'reason': why, 'scenes': bad}


def _cinematic(scenes, style):
    if not any(k in style.lower() for k in ('cinematic', 'low-poly', '3d')):
        return {'score': 0.0, 'reason': '風格沒有號稱電影感', 'scenes': []}
    issues = []
    if not any(F.is_hero(s) for s in scenes):
        issues.append('沒有任何一幕放原生招式（native_move）當高點')
    mv = sum(1 for s in scenes if F.camera_moves(s))
    if mv < len(scenes) * 0.3:
        issues.append(f'只有 {mv}/{len(scenes)} 幕有運鏡')
    lit = sum(1 for s in scenes if (s.get('lighting') or '').strip())
    if lit < len(scenes) * 0.3:
        issues.append(f'只有 {lit}/{len(scenes)} 幕寫了 lighting')
    return {'score': round(min(5.0, len(issues) * 1.8), 1), 'reason': '；'.join(issues) or '結構撐得起電影感', 'scenes': []}


def report(res, limit):
    lines = [f"反投影片評分：平均 {res['average']}（{res['verdict']}，門檻 < {limit}，任一維度 < 4.5），共 {res['scenes']} 幕"]
    for k, d in res['dimensions'].items():
        mark = '✓' if d['score'] < 2 else '!' if d['score'] < 3.5 else '✗'
        lines.append(f"  {mark} {NAMES[k]:<8} {d['score']:.1f}  {d['reason']}")
        if d.get('scenes') and d['score'] >= 2:
            lines.append(f"      相關幕：{', '.join(map(str, d['scenes']))}")
    return '\n'.join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description='反投影片評分（分鏡體檢）')
    ap.add_argument('storyboard')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--max', type=float, default=3.0, help='平均分要低於這個值才通過（預設 3.0）')
    a = ap.parse_args(argv)
    res = score(F.load(a.storyboard))
    res['pass'] = res['average'] < a.max and res['verdict'] in ('strong', 'acceptable')
    print(json.dumps(res, ensure_ascii=False, indent=1) if a.json else report(res, a.max))
    return 0 if res['pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
