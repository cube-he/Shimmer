import React from 'react';
import { View, StyleSheet, Text } from 'react-native';

interface FoodImageProps {
  type?: 'salad' | 'salmon' | 'soup' | 'chicken' | 'ramen' | 'shrimp' | 'default';
  width: number;
  height: number;
  borderRadius?: number;
}

const gradients: Record<string, string[]> = {
  salad: ['#4CAF50', '#81C784', '#A5D6A7'],
  salmon: ['#FF8A65', '#FFAB91', '#FFE0B2'],
  soup: ['#795548', '#A1887F', '#D7CCC8'],
  chicken: ['#FFB74D', '#FFD54F', '#FFF9C4'],
  ramen: ['#FF7043', '#FFAB91', '#FBE9E7'],
  shrimp: ['#EF5350', '#FF8A80', '#FFCDD2'],
  default: ['#BDBDBD', '#E0E0E0', '#F5F5F5'],
};

export function FoodImage({ type = 'default', width, height, borderRadius: br = 16 }: FoodImageProps) {
  const colors = gradients[type] || gradients.default;

  return (
    <View style={[styles.container, { width, height, borderRadius: br, backgroundColor: colors[0] }]}>
      <View style={[styles.layer1, { backgroundColor: colors[1] }]} />
      <View style={[styles.layer2, { backgroundColor: colors[2] }]} />
      <View style={styles.shine} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    overflow: 'hidden',
    position: 'relative',
  },
  layer1: {
    position: 'absolute',
    width: '70%',
    height: '70%',
    borderRadius: 999,
    top: '20%',
    left: '20%',
    opacity: 0.6,
  },
  layer2: {
    position: 'absolute',
    width: '40%',
    height: '40%',
    borderRadius: 999,
    top: '15%',
    left: '10%',
    opacity: 0.4,
  },
  shine: {
    position: 'absolute',
    width: '30%',
    height: '30%',
    borderRadius: 999,
    top: '10%',
    right: '15%',
    backgroundColor: 'rgba(255,255,255,0.25)',
  },
});
