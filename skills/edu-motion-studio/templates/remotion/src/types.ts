// SPDX-License-Identifier: AGPL-3.0-or-later
// props.json 的型別：由 scripts/style_to_remotion.py 從 style/tokens.json＋storyboard.json＋captions/ 產生。
// Theme 結構參考 OpenMontage remotion-composer 的 ThemeConfig（AGPL-3.0），改成直接對應本 skill 的風格卡 token。

export type Theme = {
  id: string;
  name: string;
  color: Record<'bg' | 'surface' | 'ink' | 'ink-2' | 'primary' | 'accent' | 'accent-2' | 'hl', string>;
  font: { display: string; body: string; mono: string; hand: string; displayWeight: number; bodyWeight: number };
  fontCss: string[];                  // Google Fonts @import 網址（--local-fonts 時為空，改用 public/fonts）
  scale: Record<'h1' | 'h2' | 'h3' | 'body' | 'label' | 'small' | 'stat' | 'breath' | 'caption', number>;
  layout: { safe: number; captionZone: number; radius: number; stroke: number; shadow: string };
  motion: { enter: number; exit: number; pop: number; move: number; hold: number; stagger: number };
  caption: { bg: string; ink: string; kw: string };
};

export type OnScreen = { text: string; in: number; out: number; kind?: string };

export type Scene = {
  id: string;
  title?: string;
  role?: string;
  task?: string;
  start: number;                      // 全片秒數
  dur: number;
  narration?: string;
  hero_state?: string;
  key_motion?: string;
  on_screen: OnScreen[];
  anchors: Record<string, number>;    // AT("關鍵字") → 全片秒數（style_to_remotion.py 預先算好）
};

export type Cue = { start: number; end: number; text: string };

export type Props = {
  fps: number;
  width: number;
  height: number;
  duration: number;
  theme: Theme;
  heroElements: string[];
  scenes: Scene[];
  cues: Cue[];
  audio?: string;                     // public/ 底下的檔名（mix.wav）
  keywords?: string[];                // 字幕關鍵詞變色
};
