import React, { useState, useRef } from 'react';
import { View, Text, StyleSheet, Dimensions, FlatList, TouchableOpacity } from 'react-native';
import { colors, borderRadius } from '../theme';
import { Icon } from '../components/Icon';

const { width } = Dimensions.get('window');

const slides = [
  { id: '1', icon: 'sparkle', title: 'AI 智能推荐', desc: '根据你的口味偏好与冰箱食材\n智能生成每日菜谱' },
  { id: '2', icon: 'camera', title: '一键导入食谱', desc: '拍照、粘贴链接或手动输入\nAI 自动解析为结构化食谱' },
  { id: '3', icon: 'calendar', title: '膳食规划', desc: '周度膳食计划 + 自动购物清单\n让每一餐都有准备' },
];

export default function OnboardingScreen({ navigation }: any) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const flatListRef = useRef<FlatList>(null);

  const handleNext = () => {
    if (currentIndex < slides.length - 1) {
      flatListRef.current?.scrollToIndex({ index: currentIndex + 1 });
      setCurrentIndex(currentIndex + 1);
    } else {
      navigation.replace('MainTabs');
    }
  };

  return (
    <View style={styles.container}>
      <TouchableOpacity style={styles.skipButton} onPress={() => navigation.replace('MainTabs')}>
        <Text style={styles.skipText}>跳过</Text>
      </TouchableOpacity>

      <FlatList
        ref={flatListRef}
        data={slides}
        horizontal
        pagingEnabled
        showsHorizontalScrollIndicator={false}
        onMomentumScrollEnd={(e) => setCurrentIndex(Math.round(e.nativeEvent.contentOffset.x / width))}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => (
          <View style={[styles.slide, { width }]}>
            <View style={styles.iconCircle}>
              <Icon name={item.icon} size={48} color={colors.primary} />
            </View>
            <Text style={styles.slideTitle}>{item.title}</Text>
            <Text style={styles.slideDesc}>{item.desc}</Text>
          </View>
        )}
      />

      <View style={styles.bottomSection}>
        <View style={styles.dots}>
          {slides.map((_, i) => (
            <View key={i} style={[styles.dot, i === currentIndex && styles.dotActive]} />
          ))}
        </View>
        <TouchableOpacity style={styles.nextButton} onPress={handleNext} activeOpacity={0.8}>
          <Text style={styles.nextText}>
            {currentIndex === slides.length - 1 ? '开始使用' : '下一步'}
          </Text>
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.backgroundWarm },
  skipButton: { position: 'absolute', top: 56, right: 24, zIndex: 10, padding: 8 },
  skipText: { fontSize: 15, color: colors.textHint },
  slide: { flex: 1, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 48 },
  iconCircle: {
    width: 100, height: 100, borderRadius: 50,
    backgroundColor: colors.primaryLight + '15', alignItems: 'center', justifyContent: 'center',
    marginBottom: 32,
  },
  slideTitle: { fontSize: 28, fontWeight: '700', color: colors.textPrimary, marginBottom: 16, textAlign: 'center' },
  slideDesc: { fontSize: 16, color: colors.textSecondary, textAlign: 'center', lineHeight: 24 },
  bottomSection: { paddingHorizontal: 32, paddingBottom: 60 },
  dots: { flexDirection: 'row', justifyContent: 'center', marginBottom: 24 },
  dot: { width: 8, height: 8, borderRadius: 4, backgroundColor: colors.border, marginHorizontal: 4 },
  dotActive: { width: 24, backgroundColor: colors.primary },
  nextButton: {
    height: 56, borderRadius: borderRadius.lg, backgroundColor: colors.primary,
    alignItems: 'center', justifyContent: 'center',
    shadowColor: colors.primary, shadowOpacity: 0.3, shadowRadius: 12, shadowOffset: { width: 0, height: 6 }, elevation: 5,
  },
  nextText: { fontSize: 18, fontWeight: '700', color: '#fff' },
});
