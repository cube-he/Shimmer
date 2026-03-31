import React from 'react';
import Svg, { Path, Circle, Rect, Line, Polyline, G } from 'react-native-svg';

interface TabIconProps {
  name: string;
  color: string;
  size: number;
}

export function TabIcon({ name, color, size }: TabIconProps) {
  const s = size || 24;
  const strokeWidth = 1.8;

  const icons: Record<string, React.ReactNode> = {
    home: (
      <Svg width={s} height={s} viewBox="0 0 24 24" fill="none">
        <Path d="M3 9.5L12 3l9 6.5V20a1 1 0 01-1 1H4a1 1 0 01-1-1V9.5z" stroke={color} strokeWidth={strokeWidth} strokeLinejoin="round" />
        <Path d="M9 21V14h6v7" stroke={color} strokeWidth={strokeWidth} strokeLinejoin="round" />
      </Svg>
    ),
    utensils: (
      <Svg width={s} height={s} viewBox="0 0 24 24" fill="none">
        <Path d="M7 2v8a3 3 0 006 0V2M10 2v20M17 2l.5 8c0 1.1.9 2 2 2h.5M17 2v20" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" />
      </Svg>
    ),
    'plus-circle': (
      <Svg width={s} height={s} viewBox="0 0 24 24" fill="none">
        <Circle cx="12" cy="12" r="9" stroke={color} strokeWidth={strokeWidth} />
        <Line x1="12" y1="8" x2="12" y2="16" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" />
        <Line x1="8" y1="12" x2="16" y2="12" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" />
      </Svg>
    ),
    cart: (
      <Svg width={s} height={s} viewBox="0 0 24 24" fill="none">
        <Path d="M6 2L3 6v14a2 2 0 002 2h14a2 2 0 002-2V6l-3-4H6z" stroke={color} strokeWidth={strokeWidth} strokeLinejoin="round" />
        <Line x1="3" y1="6" x2="21" y2="6" stroke={color} strokeWidth={strokeWidth} />
        <Path d="M16 10a4 4 0 01-8 0" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" />
      </Svg>
    ),
    settings: (
      <Svg width={s} height={s} viewBox="0 0 24 24" fill="none">
        <Circle cx="12" cy="12" r="3" stroke={color} strokeWidth={strokeWidth} />
        <Path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 01-2.83 2.83l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 012.83-2.83l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 014 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z" stroke={color} strokeWidth={strokeWidth} />
      </Svg>
    ),
  };

  return <>{icons[name] || icons.home}</>;
}
