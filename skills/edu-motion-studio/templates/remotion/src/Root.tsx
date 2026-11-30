// SPDX-License-Identifier: AGPL-3.0-or-later
import React from 'react';
import { Composition } from 'remotion';
import { Explainer } from './Explainer';
import type { Props } from './types';
import example from '../props.example.json';

// 片長、尺寸、fps 由 props.json 決定（--props=props.json）；Studio 預設載入 props.example.json
export const Root: React.FC = () => (
  <Composition
    id="Explainer"
    component={Explainer as unknown as React.FC<Record<string, unknown>>}
    defaultProps={example as unknown as Record<string, unknown>}
    calculateMetadata={({ props }) => {
      const p = props as unknown as Props;
      return { durationInFrames: Math.max(1, Math.round(p.duration * p.fps)), fps: p.fps, width: p.width, height: p.height };
    }}
    durationInFrames={300}
    fps={30}
    width={1920}
    height={1080}
  />
);
