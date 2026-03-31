/**
 * 食光 (Shimmer) 设计色彩系统
 * 基于 Figma 设计稿提取
 */
export const colors = {
  // 主色
  primary: '#C0392B',
  primaryLight: '#E74C3C',
  primaryDark: '#A93226',
  primaryGradientStart: '#E74C3C',
  primaryGradientEnd: '#C0392B',

  // 背景
  background: '#F5F5F5',
  backgroundWarm: '#FFF5F5',
  backgroundGradientStart: '#FFF5F5',
  backgroundGradientMiddle: '#FFF0ED',
  backgroundGradientEnd: '#FFFAF5',

  // 表面色
  surface: '#FFFFFF',
  surfaceElevated: '#FFFFFF',

  // 文字
  textPrimary: '#333333',
  textSecondary: '#666666',
  textHint: '#999999',
  textOnPrimary: '#FFFFFF',
  textLink: '#C0392B',

  // 状态色
  success: '#4CAF50',
  successLight: '#E8F5E9',
  warning: '#FFC107',
  warningLight: '#FFF8E1',
  error: '#F44336',
  errorLight: '#FFEBEE',
  info: '#2196F3',
  infoLight: '#E3F2FD',

  // 标签色
  tagLowCarb: '#4CAF50',
  tagHighProtein: '#2196F3',
  tagComfortFood: '#FF9800',
  tagQuick: '#9C27B0',

  // 分隔线 & 边框
  border: '#E0E0E0',
  borderLight: '#F0F0F0',
  divider: '#EEEEEE',

  // 遮罩
  overlay: 'rgba(0, 0, 0, 0.5)',
  overlayLight: 'rgba(0, 0, 0, 0.08)',

  // 阴影
  shadow: 'rgba(0, 0, 0, 0.06)',
  shadowPrimary: 'rgba(192, 57, 43, 0.3)',

  // 社交登录
  wechat: '#07C160',
  weibo: '#FF8200',
  email: '#C0392B',

  // 透明
  transparent: 'transparent',
} as const;

export type ColorKey = keyof typeof colors;
