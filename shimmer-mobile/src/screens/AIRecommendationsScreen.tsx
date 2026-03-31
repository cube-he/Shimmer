import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, ActivityIndicator, Alert } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { colors, spacing, borderRadius } from '../theme';
import { Icon, Button, FoodImage } from '../components';
import { aiAPI, recipeAPI } from '../services/api';
import { useAuthStore } from '../services/store';

const FOOD_TYPES = ['salad', 'salmon', 'soup', 'chicken', 'ramen', 'shrimp'] as const;

const mockRecommendations = [
  {
    id: 1, title: '香烤时蔬能量碗', tag: 'LOW CARB', tagColor: '#FF6B6B', total_time: 40, type: 'salad' as const,
    reason: '推荐理由：应季蔬菜，清淡健康。富含膳食纤维，平衡周末的油腻感。',
  },
  {
    id: 2, title: '柠檬香草煎三文鱼', tag: 'HIGH PROTEIN', tagColor: '#4ECDC4', total_time: 25, type: 'salmon' as const,
    reason: '推荐理由：补充优质蛋白与Omega-3。柠檬清香开胃，适合作为主菜。',
  },
  {
    id: 3, title: '黑松露野菇奶油浓汤', tag: 'COMFORT FOOD', tagColor: '#FFD93D', total_time: 35, type: 'soup' as const,
    reason: '推荐理由：口感醇厚，适合微凉的夜晚。增强免疫力，温润肠胃。',
  },
];

const tagColorMap: Record<string, string> = {
  'LOW CARB': '#FF6B6B',
  'HIGH PROTEIN': '#4ECDC4',
  'COMFORT FOOD': '#FFD93D',
};

export default function AIRecommendationsScreen({ navigation }: any) {
  const insets = useSafeAreaInsets();
  const { user } = useAuthStore();
  const [recommendations, setRecommendations] = useState<any[]>(mockRecommendations);
  const [isLoading, setIsLoading] = useState(false);
  const [nutritionData, setNutritionData] = useState({
    totalCalories: 850,
    protein: '42g',
    carbs: '35g',
    fat: '18g',
  });

  useEffect(() => {
    fetchRecommendations();
  }, []);

  const fetchRecommendations = async () => {
    try {
      setIsLoading(true);
      const res = await aiAPI.recommend({
        preferences: user?.taste_preferences || [],
      });

      const recData = res.data.recommendations || [];
      setRecommendations(recData.length > 0 ? recData : mockRecommendations);

      if (res.data.nutrition) {
        setNutritionData({
          totalCalories: res.data.nutrition.total_calories || 850,
          protein: res.data.nutrition.protein || '42g',
          carbs: res.data.nutrition.carbs || '35g',
          fat: res.data.nutrition.fat || '18g',
        });
      }
    } catch (error) {
      console.error('Failed to fetch recommendations:', error);
      setRecommendations(mockRecommendations);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCooked = async (recipeId: number) => {
    try {
      await recipeAPI.markCooked(recipeId);
      Alert.alert('成功', '已标记为做过');
    } catch (error) {
      console.error('Failed to mark cooked:', error);
      Alert.alert('错误', '标记失败，请重试');
    }
  };

  const handleRefresh = async () => {
    await fetchRecommendations();
  };

  const getRecipeFoodType = (index: number) => {
    return FOOD_TYPES[index % FOOD_TYPES.length];
  };

  const getTagColor = (tag: string): string => {
    return tagColorMap[tag] || colors.primary;
  };

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity onPress={() => navigation.goBack()} style={styles.backBtn}>
          <Icon name="chevron-left" size={24} color={colors.textPrimary} />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>AI 智能推荐</Text>
        <View style={{ width: 40 }} />
      </View>

      {isLoading ? (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color={colors.primary} />
          <Text style={styles.loadingText}>AI 正在分析你的口味...</Text>
        </View>
      ) : (
        <ScrollView contentContainerStyle={styles.scrollContent} showsVerticalScrollIndicator={false}>
          <Text style={styles.pageTitle}>为你定制的今日菜谱</Text>
          <Text style={styles.pageSubtitle}>根据你的口味偏好与冰箱食材智能生成</Text>

          {recommendations.map((recipe, index) => (
            <TouchableOpacity
              key={recipe.id}
              style={styles.recipeCard}
              activeOpacity={0.9}
              onPress={() => navigation.navigate('RecipeDetail', { recipeId: recipe.id })}
            >
              <FoodImage type={getRecipeFoodType(index)} width={342} height={220} borderRadius={16} />
              <View style={styles.timeBadge}>
                <Icon name="fire" size={12} color={colors.primary} />
                <Text style={styles.timeBadgeText}>{recipe.total_time || recipe.time} min</Text>
              </View>

              <View style={styles.cardContent}>
                <View style={styles.titleRow}>
                  <Text style={styles.recipeTitle}>{recipe.title}</Text>
                  <View style={[styles.tag, { backgroundColor: getTagColor(recipe.tag) + '18' }]}>
                    <Text style={[styles.tagText, { color: getTagColor(recipe.tag) }]}>{recipe.tag}</Text>
                  </View>
                </View>
                <View style={styles.reasonBox}>
                  <Text style={styles.reasonText}>{recipe.reason}</Text>
                </View>
                <View style={styles.actionRow}>
                  <TouchableOpacity
                    style={styles.cookedBtn}
                    onPress={() => handleCooked(recipe.id)}
                  >
                    <Text style={styles.cookedBtnText}>做了</Text>
                  </TouchableOpacity>
                  <TouchableOpacity
                    style={styles.nextBtn}
                    onPress={handleRefresh}
                  >
                    <Text style={styles.nextBtnText}>换一个</Text>
                  </TouchableOpacity>
                </View>
              </View>
            </TouchableOpacity>
          ))}

          {/* Nutrition Summary */}
          <View style={styles.nutritionCard}>
            <View style={styles.nutritionHeader}>
              <Icon name="sparkle" size={16} color={colors.primary} />
              <Text style={styles.nutritionTitle}>AI觉得这样搭配营养最均衡</Text>
            </View>
            <Text style={styles.nutritionDesc}>
              这三道菜涵盖了优质蛋白、复合碳水与多重微量元素。总热量约 {nutritionData.totalCalories}kcal，完美契合您的每日健康目标。
            </Text>
            <View style={styles.macroRow}>
              {[
                { label: '蛋白质', value: nutritionData.protein, color: '#4ECDC4' },
                { label: '碳水', value: nutritionData.carbs, color: '#FFD93D' },
                { label: '脂肪', value: nutritionData.fat, color: colors.primary },
              ].map((macro) => (
                <View key={macro.label} style={styles.macroItem}>
                  <View style={[styles.macroCircle, { borderColor: macro.color }]}>
                    <Text style={[styles.macroValue, { color: macro.color }]}>{macro.value}</Text>
                  </View>
                  <Text style={styles.macroLabel}>{macro.label}</Text>
                </View>
              ))}
            </View>
          </View>
        </ScrollView>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.backgroundWarm },
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: spacing.lg, height: 56 },
  backBtn: { width: 40, height: 40, alignItems: 'center', justifyContent: 'center' },
  headerTitle: { fontSize: 17, fontWeight: '600', color: colors.textPrimary },
  loadingContainer: { flex: 1, justifyContent: 'center', alignItems: 'center', gap: 16 },
  loadingText: { fontSize: 15, color: colors.textSecondary, marginTop: 8 },
  scrollContent: { paddingHorizontal: spacing.xxl, paddingBottom: 40 },
  pageTitle: { fontSize: 26, fontWeight: '700', color: colors.textPrimary, marginTop: 12 },
  pageSubtitle: { fontSize: 14, color: colors.textSecondary, marginTop: 8, marginBottom: 24 },
  recipeCard: {
    backgroundColor: colors.surface, borderRadius: borderRadius.lg, marginBottom: 20, overflow: 'hidden',
    shadowColor: '#000', shadowOpacity: 0.06, shadowRadius: 12, shadowOffset: { width: 0, height: 2 }, elevation: 3,
  },
  timeBadge: {
    position: 'absolute', top: 16, right: 16, flexDirection: 'row', alignItems: 'center', gap: 4,
    backgroundColor: 'rgba(255,255,255,0.9)', paddingHorizontal: 10, paddingVertical: 4, borderRadius: 12,
  },
  timeBadgeText: { fontSize: 12, fontWeight: '600', color: colors.textPrimary },
  cardContent: { padding: spacing.lg },
  titleRow: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 },
  recipeTitle: { fontSize: 20, fontWeight: '700', color: colors.textPrimary, flex: 1 },
  tag: { paddingHorizontal: 10, paddingVertical: 3, borderRadius: 12, marginLeft: 8 },
  tagText: { fontSize: 11, fontWeight: '600' },
  reasonBox: { backgroundColor: colors.backgroundWarm, borderRadius: borderRadius.sm, padding: 14, marginBottom: 16 },
  reasonText: { fontSize: 13, color: colors.textSecondary, lineHeight: 20 },
  actionRow: { flexDirection: 'row', gap: 12 },
  cookedBtn: {
    flex: 3, height: 48, borderRadius: borderRadius.md, backgroundColor: colors.success,
    alignItems: 'center', justifyContent: 'center',
    shadowColor: colors.success, shadowOpacity: 0.3, shadowRadius: 8, shadowOffset: { width: 0, height: 4 }, elevation: 3,
  },
  cookedBtnText: { fontSize: 15, fontWeight: '600', color: '#fff' },
  nextBtn: { flex: 1, height: 48, borderRadius: borderRadius.md, borderWidth: 1.5, borderColor: colors.border, alignItems: 'center', justifyContent: 'center' },
  nextBtnText: { fontSize: 14, fontWeight: '500', color: colors.textSecondary },
  nutritionCard: {
    backgroundColor: colors.surface, borderRadius: borderRadius.lg, padding: spacing.xl, marginTop: 8,
    shadowColor: '#000', shadowOpacity: 0.04, shadowRadius: 8, shadowOffset: { width: 0, height: 2 }, elevation: 2,
  },
  nutritionHeader: { flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 12 },
  nutritionTitle: { fontSize: 15, fontWeight: '600', color: colors.textPrimary },
  nutritionDesc: { fontSize: 13, color: colors.textSecondary, lineHeight: 20, marginBottom: 20 },
  macroRow: { flexDirection: 'row', justifyContent: 'space-around' },
  macroItem: { alignItems: 'center' },
  macroCircle: { width: 56, height: 56, borderRadius: 28, borderWidth: 3, alignItems: 'center', justifyContent: 'center', marginBottom: 8 },
  macroValue: { fontSize: 15, fontWeight: '700' },
  macroLabel: { fontSize: 12, color: colors.textHint },
});
