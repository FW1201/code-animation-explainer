#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Idea ported from OpenMontage (AGPL-3.0) @ 2e003e6 lib/hyperframes_style_bridge.py (playbook → runtime theme),
# reversed here: this skill's style card tokens → Remotion props.
"""把風格卡 tokens＋分鏡＋字幕轉成 Remotion 範本（templates/remotion）的 props.json。同一張風格卡兩個引擎都能用。

用法：
  python style_to_remotion.py --style style/tokens.json --storyboard storyboard.json \\
      --captions captions/ --vo vo/ --scan remotion/src --audio mix.wav --out remotion/props.json
  --captions 沒給或沒有 timeline.json 時，用 storyboard 的 duration_sec 排時間（無聲樣片）。
  --scan     掃描 .tsx 裡的 AT("關鍵字")／AT("幕", "關鍵字")，預先算成秒數放進 scene.anchors。
  --keywords 字幕要變色的詞（逗號分隔）；沒給就用 hero_elements 裡的詞。
"""
import argparse
import json
import os
import re
import sys

VAR = re.compile(r'var\(--([\w-]+)\)')
AT1 = re.compile(r'\bAT\(\s*["\']([^"\']+)["\']\s*\)')
AT2 = re.compile(r'\bAT\(\s*["\']([\w-]+)["\']\s*,\s*["\']([^"\']+)["\']\s*\)')


def resolve(v, colors, fallback):
    """CSS 值 → 純色字串：var(--x) 換成色票；color-mix() 等函式退回 fallback。"""
    if not isinstance(v, str):
        return fallback
    m = VAR.fullmatch(v.strip())
    if m:
        return colors.get(m.group(1), fallback)
    return fallback if '(' in v and not v.startswith(('#', 'rgb')) else v


def theme(tok):
    c, t, L, mo = tok['color'], tok['type'], tok['layout'], tok['motion']
    cap = tok.get('caption', {})
    fams = '&'.join('family=' + f.replace(' ', '+') for f in t.get('google', []))
    return {
        'id': tok['id'], 'name': tok['name'],
        'color': {k: c[k] for k in ('bg', 'surface', 'ink', 'ink-2', 'primary', 'accent', 'accent-2', 'hl')},
        'font': {'display': t['display']['family'], 'body': t['body']['family'], 'mono': t['mono'], 'hand': t['hand'],
                 'displayWeight': t['display'].get('weight', 700), 'bodyWeight': t['body'].get('weight', 400)},
        'fontCss': [] if tok.get('_local_fonts') or not fams else [f'https://fonts.googleapis.com/css2?{fams}&display=swap'],
        'scale': t['scale'],
        'layout': {'safe': L.get('safe', 96), 'captionZone': L.get('caption_zone', 160), 'radius': L.get('radius', 8),
                   'stroke': L.get('stroke', 2), 'shadow': resolve(L.get('shadow', 'none'), c, 'none')},
        'motion': {k: mo['dur'][k] for k in ('enter', 'exit', 'pop', 'move', 'hold')} | {'stagger': mo.get('stagger', 0.05)},
        'caption': {'bg': resolve(cap.get('bg'), c, c['surface']), 'ink': resolve(cap.get('ink'), c, c['ink']),
                    'kw': resolve(cap.get('kw'), c, c['primary'])},
    }


def scan_at(paths):
    one, two = set(), set()
    for p in paths or []:
        for root, _, fs in os.walk(p) if os.path.isdir(p) else [(os.path.dirname(p), None, [os.path.basename(p)])]:
            for f in fs:
                if f.endswith(('.tsx', '.ts', '.jsx', '.js', '.html')) and f != 'timing.js':
                    src = open(os.path.join(root, f), encoding='utf-8', errors='ignore').read()
                    two |= set(AT2.findall(src))
                    one |= {m for m in AT1.findall(src)}
    return one, two


def main(argv=None):
    ap = argparse.ArgumentParser(description='風格卡 tokens＋分鏡＋字幕 → Remotion props.json')
    ap.add_argument('--style', required=True)
    ap.add_argument('--storyboard', required=True)
    ap.add_argument('--captions', default='captions')
    ap.add_argument('--vo', default='vo')
    ap.add_argument('--scan', nargs='*')
    ap.add_argument('--audio')
    ap.add_argument('--keywords')
    ap.add_argument('--lead', type=float, default=0.5)
    ap.add_argument('--end-hold', type=float, default=1.5)
    ap.add_argument('--out', default='props.json')
    a = ap.parse_args(argv)
    tok = json.load(open(a.style, encoding='utf-8'))
    sb = json.load(open(a.storyboard, encoding='utf-8'))
    tl_path, cues_path = os.path.join(a.captions, 'timeline.json'), os.path.join(a.captions, 'cues.json')
    tl = {x['id']: x for x in json.load(open(tl_path, encoding='utf-8'))} if os.path.exists(tl_path) else {}
    cues = json.load(open(cues_path, encoding='utf-8')) if os.path.exists(cues_path) else []
    one, two = scan_at(a.scan)
    scenes, t = [], 0.0
    for s in sb['scenes']:
        x = tl.get(s['id'], {'start': t, 'dur': s.get('duration_sec', 5)})
        anchors = {}
        al_path = os.path.join(a.vo, f"{s['id']}.align.json")
        if os.path.exists(al_path):
            al = json.load(open(al_path, encoding='utf-8'))['alignment']
            text, starts = ''.join(al['characters']), al['character_start_times_seconds']
            for kw in one | {k for sid, k in two if sid == s['id']}:
                i = text.find(kw)
                if i >= 0:
                    anchors[kw] = round(x['start'] + a.lead + starts[i], 3)
        scenes.append({'id': s['id'], 'title': s.get('title', ''), 'role': s.get('role', ''), 'task': s.get('task', ''),
                       'start': round(x['start'], 3), 'dur': round(x['dur'], 3), 'narration': s.get('narration', ''),
                       'hero_state': s.get('hero_state', ''), 'key_motion': s.get('key_motion', ''),
                       'on_screen': s.get('on_screen', []), 'anchors': anchors})
        t = x['start'] + x['dur']
    missing = sorted(kw for kw in one if not any(kw in sc['anchors'] for sc in scenes))
    kws = [k.strip() for k in a.keywords.split(',')] if a.keywords else [w for h in sb.get('hero_elements', []) for w in re.findall(r'[一-鿿]', h.split('：')[-1])]
    props = {'fps': sb.get('fps', 30), 'width': sb.get('width', 1920), 'height': sb.get('height', 1080),
             'duration': round(t + a.end_hold, 3), 'theme': theme(tok), 'heroElements': sb.get('hero_elements', []),
             'scenes': scenes, 'cues': [{'start': round(c['start'], 3), 'end': round(c['end'], 3), 'text': c['text']} for c in cues],
             'keywords': kws}
    if a.audio:
        props['audio'] = os.path.basename(a.audio)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(props, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"{tok['name']} → {a.out}：{len(scenes)} 幕、{len(props['cues'])} 則字幕、全片 {props['duration']} 秒"
          + (f"；音檔請放在 public/{props['audio']}" if a.audio else ''))
    if missing:
        print('  ✗ 找不到的 AT() 關鍵字：' + '、'.join(missing))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
