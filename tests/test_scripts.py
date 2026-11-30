import glob
import json
import re
import os
import shutil
import subprocess
import sys
import wave

import pytest

from conftest import EXAMPLE, FIXTURES, SCRIPTS, SKILL, STYLES

STYLE_IDS = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(STYLES, '*.json')))
TEMPLATE = os.path.join(SKILL, 'assets', 'storyboard.template.json')
has_ffmpeg = shutil.which('ffmpeg') and shutil.which('ffprobe')


# ---------- 風格系統 ----------

def test_style_list(run):
    r = run('style_apply.py', '--list')
    assert r.returncode == 0
    for sid in STYLE_IDS:
        assert sid in r.stdout


@pytest.mark.parametrize('sid', STYLE_IDS)
def test_style_apply_every_card(run, tmp_path, sid):
    r = run('style_apply.py', sid, '--out', tmp_path)
    assert r.returncode == 0, r.stderr
    for f in ('tokens.css', 'tokens.js', 'tokens.json', 'kit.css', 'board.html', 'sketch.js', 'assets.js'):
        assert (tmp_path / f).exists(), f
    json.loads((tmp_path / 'tokens.json').read_text(encoding='utf-8'))


def test_style_lint_example_clean(run):
    r = run('style_lint.py', os.path.join(EXAMPLE, 'style', 'tokens.json'), os.path.join(EXAMPLE, 'compositions'))
    assert r.returncode == 0, r.stdout


def test_style_lint_catches_hardcoded(run, tmp_path):
    bad = tmp_path / 'bad.html'
    bad.write_text('<div style="color:#123456;font-family:Arial">x</div><script>Math.random()</script>', encoding='utf-8')
    r = run('style_lint.py', os.path.join(EXAMPLE, 'style', 'tokens.json'), bad)
    assert r.returncode == 1


# ---------- 分鏡體檢 ----------

def test_slideshow_risk_template_passes(run):
    r = run('slideshow_risk.py', TEMPLATE, '--json')
    assert r.returncode == 0, r.stdout
    assert json.loads(r.stdout)['verdict'] in ('strong', 'acceptable')


def test_slideshow_risk_flags_slides(run):
    r = run('slideshow_risk.py', os.path.join(FIXTURES, 'storyboard-slideshow.json'), '--json')
    res = json.loads(r.stdout)
    assert r.returncode == 1
    assert res['verdict'] in ('revise', 'fail')
    assert res['dimensions']['typography_overreliance']['score'] >= 2.5


def test_variation_check_template_passes(run):
    r = run('variation_check.py', TEMPLATE)
    assert r.returncode == 0, r.stdout


def test_variation_check_flags_slides(run):
    r = run('variation_check.py', os.path.join(FIXTURES, 'storyboard-slideshow.json'), '--json')
    res = json.loads(r.stdout)
    assert r.returncode == 1
    text = '\n'.join(res['violations'])
    for needle in ('景別', '靜態', 'native_move', '空話', '轉場', 'hero_elements', 'delivery_promise'):
        assert needle in text, needle


def test_sb_fields_shot_parsing():
    import sb_fields as F
    assert F.shot_size({'shot': '全景 1.04x→1x'}) == 'FS'
    assert F.shot_size({'shot': '大特寫'}) == 'ECU'
    assert F.shot_size({'shot': 'MS push'}) == 'MS'
    assert F.shot_size({}) == 'unspecified'
    assert F.camera_moves({'camera': '定場微推'}) is True
    assert F.camera_moves({'camera': '靜止'}) is False


# ---------- 字幕與同步 ----------

def test_captions_read_sync(run, tmp_path):
    vo = tmp_path / 'vo'
    vo.mkdir()
    for f in glob.glob(os.path.join(EXAMPLE, 'vo', '*.align.json')):
        shutil.copy(f, vo)
        w = wave.open(str(vo / (os.path.basename(f).split('.')[0] + '.wav')), 'wb')
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b'\0\0' * 800); w.close()
    sb = os.path.join(EXAMPLE, 'storyboard.json')
    cap = tmp_path / 'cap'
    r = run('build_captions.py', sb, '--vo', vo, '--out', cap)
    assert r.returncode == 0, r.stderr
    assert (cap / 'captions.srt').read_text(encoding='utf-8').startswith('1\n')
    r = run('read_check.py', cap / 'cues.json', '--storyboard', sb, '--timeline', cap / 'timeline.json')
    assert r.returncode == 0, r.stdout
    r = run('sync_check.py', sb, '--html', os.path.join(EXAMPLE, 'compositions'), '--cues', cap / 'cues.json', '--vo', vo)
    assert r.returncode == 0, r.stdout


# ---------- 素材與配樂 ----------

def test_excalidraw_prep(run, tmp_path):
    r = run('excalidraw_prep.py', os.path.join(EXAMPLE, 'photosynthesis.excalidraw'), '--out', tmp_path)
    assert r.returncode == 0, r.stderr
    steps = json.loads((tmp_path / 'photosynthesis.steps.json').read_text(encoding='utf-8'))
    assert steps


@pytest.mark.parametrize('mode,channels', [('general', 2), ('qin', 1)])
def test_bgm_modes(run, tmp_path, mode, channels):
    pytest.importorskip('numpy')
    out = tmp_path / f'{mode}.wav'
    r = run('bgm.py', 6, out, '--mode', mode)
    assert r.returncode == 0, r.stderr
    w = wave.open(str(out))
    assert w.getnchannels() == channels and abs(w.getnframes() / w.getframerate() - 6) < 0.01


def test_doctor_json(run):
    r = run('doctor.py', '--json')
    groups = {c['group'] for c in json.loads(r.stdout)['checks']}
    assert {'基本出片', '參考影片'} <= groups


# ---------- 參考影片分析 ----------

@pytest.mark.skipif(not has_ffmpeg, reason='需要 ffmpeg')
def test_ref_analyze(run, tmp_path):
    vid = tmp_path / 'ref clip.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=red:s=320x180:d=3', '-f', 'lavfi',
                    '-i', 'color=c=blue:s=320x180:d=4', '-f', 'lavfi', '-i', 'testsrc2=s=320x180:d=3', '-f', 'lavfi',
                    '-i', 'sine=f=440:d=10', '-filter_complex', '[0][1][2]concat=n=3:v=1:a=0[v]', '-map', '[v]',
                    '-map', '3', '-shortest', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', str(vid)], check=True)
    srt = tmp_path / 'ref.srt'
    srt.write_text('1\n00:00:00,500 --> 00:00:03,000\n今天我們來看三個介詞\n', encoding='utf-8')
    out = tmp_path / 'out'
    r = run('ref_analyze.py', vid, '--out', out, '--transcript', srt)
    assert r.returncode == 0, r.stderr
    res = json.loads((out / 'reference-analysis.json').read_text(encoding='utf-8'))
    assert res['cuts'] == pytest.approx([3.0, 7.0], abs=0.15)
    assert res['shots_stats']['count'] == 3
    assert res['speech_rate']['unit'] == '字／秒'
    assert (out / 'contact.jpg').exists() and (out / 'reference-analysis.md').exists()
    assert len(list((out / 'frames').glob('*.jpg'))) == len(res['keyframes'])


# ---------- 逐格渲染 ----------

def _playwright_ready():
    if not shutil.which('node'):
        return False
    r = subprocess.run(['node', '-e', "require('playwright')"], capture_output=True, cwd=SCRIPTS)
    return r.returncode == 0 and os.path.isdir(os.path.join(EXAMPLE, 'node_modules', 'gsap'))


@pytest.mark.skipif(not _playwright_ready(), reason='需要 node、playwright 與範例的 npm ci')
def test_render_seek_smoke(run, tmp_path):
    r = run('render_seek.mjs', os.path.join(EXAMPLE, 'compositions', 'demo.html'), str(tmp_path) + '/', '--at', '2,30',
            '--overlap', runner=['node'])
    assert r.returncode == 0, r.stdout + r.stderr
    assert '重疊問題 0 個' in r.stdout
    assert len(list(tmp_path.glob('*.png'))) == 2


@pytest.mark.skipif(not _playwright_ready(), reason='需要 node 與 playwright')
def test_three_kit_deterministic(run, tmp_path):
    r = run('style_apply.py', 'low-poly', '--out', tmp_path / 'style')
    assert r.returncode == 0 and (tmp_path / 'style' / 'three-kit.js').exists()
    shutil.copy(os.path.join(FIXTURES, 'three-smoke.html'), tmp_path / 'page.html')
    shots = []
    for i in (1, 2):
        out = tmp_path / f'run{i}'
        r = run('render_seek.mjs', tmp_path / 'page.html', str(out) + '/', '--at', '0.5,2.5', '--gl', '--size', '1280x720', runner=['node'])
        assert r.returncode == 0, r.stdout + r.stderr
        shots.append(sorted(out.glob('*.png')))
    assert len(shots[0]) == 2
    for a, b in zip(*shots):
        assert a.stat().st_size > 20000                    # 不是空白畫面
        if a.read_bytes() == b.read_bytes():
            continue
        # SwiftShader 多執行緒光柵化在部分機器上會有個別像素差一階；要求畫面幾乎相同（PSNR ≥ 45 dB），
        # 而不是逐位元組相同。真正的不決定性（Math.random、即時物理）會讓 PSNR 掉到 20–30 dB。
        r = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(a), '-i', str(b), '-lavfi', 'psnr', '-f', 'null', '-'],
                           capture_output=True, text=True)
        m = re.search(r'average:(inf|[\d.]+)', r.stderr)
        assert m, r.stderr[-300:]
        assert m.group(1) == 'inf' or float(m.group(1)) >= 45, f'{a.name} PSNR {m.group(1)} dB'


def _fake_vo(tmp_path):
    vo = tmp_path / 'vo'
    vo.mkdir()
    for f in glob.glob(os.path.join(EXAMPLE, 'vo', '*.align.json')):
        shutil.copy(f, vo)
        w = wave.open(str(vo / (os.path.basename(f).split('.')[0] + '.wav')), 'wb')
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b'\0\0' * 800); w.close()
    return vo


def test_beat_grid_snaps_cuts(run, tmp_path):
    pytest.importorskip('numpy')
    vo, sb = _fake_vo(tmp_path), os.path.join(EXAMPLE, 'storyboard.json')
    beats = tmp_path / 'beats.json'
    assert run('bgm.py', 120, tmp_path / 'b.wav', '--mode', 'chip', '--beats', beats).returncode == 0
    assert (tmp_path / 'beats.js').read_text(encoding='utf-8').startswith('// bgm.py')
    html = os.path.join(EXAMPLE, 'compositions')
    for snap, want in ((False, 1), (True, 0)):
        cap = tmp_path / f'cap{snap}'
        extra = ['--beats', beats] if snap else []
        assert run('build_captions.py', sb, '--vo', vo, '--out', cap, *extra).returncode == 0
        r = run('sync_check.py', sb, '--html', html, '--cues', cap / 'cues.json', '--vo', vo,
                '--beats', beats, '--timeline', cap / 'timeline.json')
        assert r.returncode == want, r.stdout


def test_style_to_remotion(run, tmp_path):
    vo, sb = _fake_vo(tmp_path), os.path.join(EXAMPLE, 'storyboard.json')
    assert run('style_apply.py', 'kinetic-type', '--out', tmp_path / 'style').returncode == 0
    cap = tmp_path / 'cap'
    assert run('build_captions.py', sb, '--vo', vo, '--out', cap).returncode == 0
    out = tmp_path / 'props.json'
    r = run('style_to_remotion.py', '--style', tmp_path / 'style' / 'tokens.json', '--storyboard', sb, '--captions', cap,
            '--vo', vo, '--scan', os.path.join(EXAMPLE, 'compositions'), '--out', out)
    assert r.returncode == 0, r.stdout
    p = json.loads(out.read_text(encoding='utf-8'))
    assert p['theme']['id'] == 'kinetic-type' and p['theme']['color']['primary'].startswith('#')
    assert len(p['scenes']) == 9 and p['cues'] and any(s['anchors'] for s in p['scenes'])
    assert abs(p['scenes'][1]['start'] - (p['scenes'][0]['start'] + p['scenes'][0]['dur'])) < 0.01


def test_keys_lookup_order(tmp_path, monkeypatch):
    import importlib
    import keys
    importlib.reload(keys)
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv('DEMO_KEY', raising=False)
    monkeypatch.setattr(keys, 'USER_ENV', str(tmp_path / 'user.env'))
    assert keys.get('DEMO_KEY') is None
    (tmp_path / 'user.env').write_text('DEMO_KEY=from-user\n', encoding='utf-8')
    assert keys.get('DEMO_KEY', with_source=True) == ('from-user', str(tmp_path / 'user.env'))
    (tmp_path / '.env').write_text('DEMO_KEY="from-project"\n', encoding='utf-8')
    assert keys.get('DEMO_KEY') == 'from-project'
    monkeypatch.setenv('DEMO_KEY', 'from-env')
    assert keys.get('DEMO_KEY') == 'from-env'


# ---------- Omni 影片素材（不連網） ----------

def test_omni_prompt_and_extract():
    import base64
    import omni_gen
    p = omni_gen.build_prompt('藍點左到右', seconds=3, aspect='9:16', style='neon-circuit')
    assert '長度約 3 秒' in p and '畫面比例 9:16' in p and '#00D4FF' in p and '不要：' in p
    assert omni_gen.cache_key('m', p) == omni_gen.cache_key('m', p) != omni_gen.cache_key('m2', p)
    resp = {'status': 'completed', 'steps': [{'type': 'thought'}, {'type': 'model_output', 'content': [
        {'type': 'video', 'mime_type': 'video/mp4', 'data': base64.b64encode(b'MP4DATA').decode()}]}]}
    assert omni_gen.extract_video(resp) == (b'MP4DATA', 'video/mp4')
    with pytest.raises(ValueError, match='只會文字'):
        omni_gen.extract_video({'steps': [{'content': [{'type': 'text', 'text': '只會文字'}]}]})


def test_omni_gate_and_cache(run, tmp_path):
    import omni_gen
    out = tmp_path / 'clip.mp4'
    env = {**os.environ, 'OMNI_CACHE': str(tmp_path / 'cache')}
    cmd = [sys.executable, os.path.join(SCRIPTS, 'omni_gen.py'), '藍點左到右', '--seconds', '2', '--out', str(out), '--json']
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr
    rec = json.loads(r.stdout)
    assert rec['status'] == 'estimate' and rec['est_output_tokens'] == 2 * omni_gen.TOKENS_PER_SEC and not out.exists()
    (tmp_path / 'cache').mkdir()
    (tmp_path / 'cache' / (rec['cache_key'] + '.mp4')).write_bytes(b'CACHED')
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    assert json.loads(r.stdout)['status'] == 'cached' and out.read_bytes() == b'CACHED'
    assert len((tmp_path / 'omni_log.jsonl').read_text(encoding='utf-8').splitlines()) == 1
