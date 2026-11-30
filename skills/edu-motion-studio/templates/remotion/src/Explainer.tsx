// SPDX-License-Identifier: AGPL-3.0-or-later
// Explainer：分鏡的每一幕一個 <Sequence>，字幕疊在最上層。畫面只由 frame 決定（Remotion 本來就是時間的函數）。
// 這是骨架：每幕預設用 <SceneCard> 演出 on_screen；真正的畫面請照分鏡卡在 scenes/ 裡寫元件，用 sceneComponents 掛上。
import React from 'react';
import { AbsoluteFill, Audio, Easing, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import type { Cue, Props, Scene, Theme } from './types';

export const ThemeContext = React.createContext<Theme | null>(null);
export const useTheme = () => {
  const t = React.useContext(ThemeContext);
  if (!t) throw new Error('useTheme 要在 <Explainer> 裡用');
  return t;
};

/** 依秒數取 0→1 的進度（夾在範圍內），easing 預設 easeOut cubic */
export function useProgress(t0: number, dur: number, ease = Easing.out(Easing.cubic)) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return interpolate(frame / fps, [t0, t0 + Math.max(dur, 1 / fps)], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
}

/** 預設幕：標題＋on_screen 依 in/out 進出（字卡只是起點，請換成真正演出概念的畫面） */
export const SceneCard: React.FC<{ scene: Scene }> = ({ scene }) => {
  const th = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;                       // 本幕內的秒數
  const titleIn = useProgress(0, th.motion.enter);
  return (
    <AbsoluteFill style={{ padding: th.layout.safe, paddingBottom: th.layout.captionZone, background: th.color.bg, color: th.color.ink }}>
      {scene.title ? (
        <div style={{ fontFamily: th.font.display, fontWeight: th.font.displayWeight, fontSize: th.scale.h2,
          opacity: titleIn, transform: `translateY(${(1 - titleIn) * 40}px)` }}>{scene.title}</div>
      ) : null}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 32, marginTop: 48, alignItems: 'flex-start' }}>
        {scene.on_screen.map((o, i) => {
          const p = interpolate(t, [o.in, o.in + th.motion.enter, o.out - th.motion.exit, o.out], [0, 1, 1, 0],
            { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          const big = o.kind === 'title' || o.kind === 'stat';
          return (
            <div key={i} style={{ opacity: p, transform: `scale(${0.92 + 0.08 * p})`,
              fontFamily: big ? th.font.display : th.font.body, fontWeight: big ? th.font.displayWeight : th.font.bodyWeight,
              fontSize: big ? th.scale.h1 : th.scale.body, background: big ? 'transparent' : th.color.surface,
              padding: big ? 0 : '16px 28px', borderRadius: th.layout.radius, boxShadow: big ? 'none' : th.layout.shadow }}>{o.text}</div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** 字幕：關鍵詞用 caption.kw 變色；樣式來自風格卡 caption 欄 */
export const Captions: React.FC<{ cues: Cue[]; keywords?: string[] }> = ({ cues, keywords = [] }) => {
  const th = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const cue = cues.find(c => t >= c.start && t < c.end);
  if (!cue) return null;
  const re = keywords.length ? new RegExp(`(${keywords.map(k => k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})`) : null;
  const parts = re ? cue.text.split(re) : [cue.text];
  return (
    <AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center', paddingBottom: Math.round(th.layout.captionZone * 0.3) }}>
      <div style={{ background: th.caption.bg, color: th.caption.ink, fontFamily: th.font.body, fontSize: th.scale.caption,
        padding: '10px 32px', borderRadius: 999, maxWidth: '80%', textAlign: 'center', lineHeight: 1.4 }}>
        {parts.map((s, i) => (keywords.includes(s) ? <span key={i} style={{ color: th.caption.kw }}>{s}</span> : <React.Fragment key={i}>{s}</React.Fragment>))}
      </div>
    </AbsoluteFill>
  );
};

/** 等 Google Fonts 載入完才開始渲染（否則前幾格會是系統字型） */
const FontLoader: React.FC<{ urls: string[]; families: string[] }> = ({ urls, families }) => {
  const [handle] = React.useState(() => (urls.length ? delayRender('載入字型') : null));
  React.useEffect(() => {
    if (handle === null) return;
    urls.forEach(u => {
      if (!document.querySelector(`link[href="${u}"]`)) {
        const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = u; document.head.appendChild(l);
      }
    });
    const first = (f: string) => f.split(',')[0].trim();
    const wait = () => Promise.all(families.map(f => document.fonts.load(`400 40px ${first(f)}`, '永字八法')));
    const timer = setTimeout(() => continueRender(handle), 15000);   // 字型拿不到也別卡死
    // link 插入後 stylesheet 要先下載，等一下再 load
    setTimeout(() => wait().then(() => document.fonts.ready).finally(() => { clearTimeout(timer); continueRender(handle); }), 300);
  }, [handle, urls, families]);
  return null;
};

export type SceneComponent = React.FC<{ scene: Scene }>;

export const Explainer: React.FC<Props & { sceneComponents?: Record<string, SceneComponent> }> = (p) => {
  const { fps } = useVideoConfig();
  return (
    <ThemeContext.Provider value={p.theme}>
      <AbsoluteFill style={{ background: p.theme.color.bg }}>
        <FontLoader urls={p.theme.fontCss} families={[p.theme.font.display, p.theme.font.body]} />
        {p.scenes.map(s => {
          const C = p.sceneComponents?.[s.id] ?? SceneCard;
          return (
            <Sequence key={s.id} from={Math.round(s.start * fps)} durationInFrames={Math.max(1, Math.round(s.dur * fps))} name={s.id}>
              <C scene={s} />
            </Sequence>
          );
        })}
        <Captions cues={p.cues} keywords={p.keywords} />
        {p.audio ? <Audio src={staticFile(p.audio)} /> : null}
      </AbsoluteFill>
    </ThemeContext.Provider>
  );
};
