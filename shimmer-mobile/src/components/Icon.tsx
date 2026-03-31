import React from 'react';
import Svg, { Path, Circle, Line, Polyline, Rect, G } from 'react-native-svg';

interface IconProps {
  name: string;
  size?: number;
  color?: string;
}

export function Icon({ name, size = 24, color = '#333' }: IconProps) {
  const sw = 1.8;

  switch (name) {
    case 'chevron-left':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M15 18l-6-6 6-6" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" /></Svg>;
    case 'chevron-right':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M9 18l6-6-6-6" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" /></Svg>;
    case 'calendar':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Rect x="3" y="4" width="18" height="18" rx="2" stroke={color} strokeWidth={sw} /><Line x1="16" y1="2" x2="16" y2="6" stroke={color} strokeWidth={sw} strokeLinecap="round" /><Line x1="8" y1="2" x2="8" y2="6" stroke={color} strokeWidth={sw} strokeLinecap="round" /><Line x1="3" y1="10" x2="21" y2="10" stroke={color} strokeWidth={sw} /></Svg>;
    case 'share':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M4 12v8a2 2 0 002 2h12a2 2 0 002-2v-8" stroke={color} strokeWidth={sw} strokeLinecap="round" /><Polyline points="16 6 12 2 8 6" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" /><Line x1="12" y1="2" x2="12" y2="15" stroke={color} strokeWidth={sw} strokeLinecap="round" /></Svg>;
    case 'heart':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" /></Svg>;
    case 'clock':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Circle cx="12" cy="12" r="10" stroke={color} strokeWidth={sw} /><Polyline points="12 6 12 12 16 14" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" /></Svg>;
    case 'star':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" stroke={color} strokeWidth={sw} strokeLinejoin="round" /></Svg>;
    case 'fire':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M12 22c4.97 0 8-3.58 8-8 0-2.52-1.69-5.38-4-7.5.45 2.08-1.34 3.5-3 3.5 1-3.5-1-7-4-9 0 3.5-2.76 5.92-4 8.5C3.69 12.58 4 16.42 4 18c0 2.76 3.03 4 8 4z" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" /></Svg>;
    case 'phone':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Rect x="5" y="2" width="14" height="20" rx="3" stroke={color} strokeWidth={sw} /><Line x1="10" y1="18" x2="14" y2="18" stroke={color} strokeWidth={sw} strokeLinecap="round" /></Svg>;
    case 'shield':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" stroke={color} strokeWidth={sw} strokeLinejoin="round" /></Svg>;
    case 'search':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Circle cx="11" cy="11" r="8" stroke={color} strokeWidth={sw} /><Line x1="21" y1="21" x2="16.65" y2="16.65" stroke={color} strokeWidth={sw} strokeLinecap="round" /></Svg>;
    case 'sparkle':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill={color}><Path d="M12 2L14.2 8.4 21 9.2 16 14 17.6 21 12 17.2 6.4 21 8 14 3 9.2 9.8 8.4z" /></Svg>;
    case 'dice':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Rect x="4" y="4" width="16" height="16" rx="2" stroke={color} strokeWidth={sw} /><Circle cx="8.5" cy="8.5" r="1" fill={color} /><Circle cx="15.5" cy="8.5" r="1" fill={color} /><Circle cx="8.5" cy="15.5" r="1" fill={color} /><Circle cx="15.5" cy="15.5" r="1" fill={color} /><Circle cx="12" cy="12" r="1" fill={color} /></Svg>;
    case 'check':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Polyline points="20 6 9 17 4 12" stroke={color} strokeWidth={2.5} strokeLinecap="round" strokeLinejoin="round" /></Svg>;
    case 'plus':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Line x1="12" y1="5" x2="12" y2="19" stroke={color} strokeWidth={sw} strokeLinecap="round" /><Line x1="5" y1="12" x2="19" y2="12" stroke={color} strokeWidth={sw} strokeLinecap="round" /></Svg>;
    case 'minus':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Line x1="5" y1="12" x2="19" y2="12" stroke={color} strokeWidth={sw} strokeLinecap="round" /></Svg>;
    case 'map-pin':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z" stroke={color} strokeWidth={sw} /><Circle cx="12" cy="10" r="3" stroke={color} strokeWidth={sw} /></Svg>;
    case 'shopping-bag':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M6 2L3 6v14a2 2 0 002 2h14a2 2 0 002-2V6l-3-4H6z" stroke={color} strokeWidth={sw} strokeLinejoin="round" /><Line x1="3" y1="6" x2="21" y2="6" stroke={color} strokeWidth={sw} /><Path d="M16 10a4 4 0 01-8 0" stroke={color} strokeWidth={sw} strokeLinecap="round" /></Svg>;
    case 'camera':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M23 19a2 2 0 01-2 2H3a2 2 0 01-2-2V8a2 2 0 012-2h4l2-3h6l2 3h4a2 2 0 012 2v11z" stroke={color} strokeWidth={sw} /><Circle cx="12" cy="13" r="4" stroke={color} strokeWidth={sw} /></Svg>;
    case 'link':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M10 13a5 5 0 007.54.54l3-3a5 5 0 00-7.07-7.07l-1.72 1.71" stroke={color} strokeWidth={sw} strokeLinecap="round" /><Path d="M14 11a5 5 0 00-7.54-.54l-3 3a5 5 0 007.07 7.07l1.71-1.71" stroke={color} strokeWidth={sw} strokeLinecap="round" /></Svg>;
    case 'edit':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M17 3a2.83 2.83 0 114 4L7.5 20.5 2 22l1.5-5.5L17 3z" stroke={color} strokeWidth={sw} /></Svg>;
    case 'user':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M20 21v-2a4 4 0 00-4-4H8a4 4 0 00-4 4v2" stroke={color} strokeWidth={sw} strokeLinecap="round" /><Circle cx="12" cy="7" r="4" stroke={color} strokeWidth={sw} /></Svg>;
    case 'bell':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" /><Path d="M13.73 21a2 2 0 01-3.46 0" stroke={color} strokeWidth={sw} /></Svg>;
    case 'info':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Circle cx="12" cy="12" r="10" stroke={color} strokeWidth={sw} /><Line x1="12" y1="16" x2="12" y2="12" stroke={color} strokeWidth={sw} strokeLinecap="round" /><Circle cx="12" cy="8" r="0.5" fill={color} stroke={color} strokeWidth={0.5} /></Svg>;
    case 'log-out':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M9 21H5a2 2 0 01-2-2V5a2 2 0 012-2h4" stroke={color} strokeWidth={sw} strokeLinecap="round" /><Polyline points="16 17 21 12 16 7" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" /><Line x1="21" y1="12" x2="9" y2="12" stroke={color} strokeWidth={sw} strokeLinecap="round" /></Svg>;
    case 'wechat':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill={color}><Path d="M8.5 11a1 1 0 100-2 1 1 0 000 2zm5 0a1 1 0 100-2 1 1 0 000 2zM12 2C6.48 2 2 5.82 2 10.5c0 2.7 1.5 5.1 3.8 6.6l-.5 2.9 3.2-1.6c1.1.3 2.3.5 3.5.5 5.52 0 10-3.82 10-8.5S17.52 2 12 2z" /></Svg>;
    case 'mail':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Rect x="2" y="4" width="20" height="16" rx="2" stroke={color} strokeWidth={sw} /><Path d="M22 7l-10 5L2 7" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" /></Svg>;
    case 'chopsticks':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Line x1="8" y1="3" x2="12" y2="21" stroke={color} strokeWidth={sw} strokeLinecap="round" /><Line x1="16" y1="3" x2="12" y2="21" stroke={color} strokeWidth={sw} strokeLinecap="round" /></Svg>;
    case 'filter':
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Path d="M22 3H2l8 9.46V19l4 2v-8.54L22 3z" stroke={color} strokeWidth={sw} strokeLinejoin="round" /></Svg>;
    default:
      return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none"><Circle cx="12" cy="12" r="10" stroke={color} strokeWidth={sw} /></Svg>;
  }
}
