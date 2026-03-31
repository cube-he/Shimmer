import React, { useState, useEffect, useCallback } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, TextInput, ActivityIndicator } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { colors, spacing, borderRadius } from '../theme';
import { Icon, FoodImage } from '../components';
import { recipeAPI } from '../services/api';
import { useRecipeStore } from '../services/store';
import { Recipe } from '../types';

const categories = ['全部', '早餐', '午餐', '晚餐', '汤品', '沙拉', '甜品', '快手菜'];
const FOOD_TYPES = ['salad', 'salmon', 'soup', 'chicken', 'ramen', 'shrimp'] as const;

const defaultRecipes = [
  { id: 1, title: '香烤时蔬能量碗', total_time: 40, difficulty: 'easy' as const, category: '沙拉' },
  { id: 2, title: '柠檬香草煎三文鱼', total_time: 25, difficulty: 'medium' as const, category: '午餐' },
  { id: 3, title: '黑松露野菇浓汤', total_time: 35, difficulty: 'medium' as const, category: '汤品' },
  { id: 4, title: '秘制牛油果烤鸡沙拉', total_time: 30, difficulty: 'medium' as const, category: '沙拉' },
  { id: 5, title: '日式味噌拉面', total_time: 50, difficulty: 'medium' as const, category: '午餐' },
  { id: 6, title: '蒜香黄油虾', total_time: 18, difficulty: 'easy' as const, category: '快手菜' },
];

const difficultyMap = {
  'easy': '简单',
  'medium': '中等',
  'hard': '困难',
};

export default function RecipeLibraryScreen({ navigation }: any) {
  const insets = useSafeAreaInsets();
  const { recipes, setRecipes, setLoading, isLoading } = useRecipeStore();
  const [selectedCategory, setSelectedCategory] = useState('全部');
  const [searchText, setSearchText] = useState('');
  const [displayRecipes, setDisplayRecipes] = useState<any[]>(defaultRecipes);
  const [searchTimer, setSearchTimer] = useState<NodeJS.Timeout | null>(null);

  useEffect(() => {
    fetchRecipes();
  }, []);

  useEffect(() => {
    if (searchTimer) clearTimeout(searchTimer);

    const timer = setTimeout(() => {
      if (searchText.trim()) {
        fetchRecipes({ search: searchText });
      } else {
        fetchRecipes();
      }
    }, 500);

    setSearchTimer(timer);
    return () => clearTimeout(timer);
  }, [searchText]);

  const fetchRecipes = useCallback(async (params?: any) => {
    try {
      setLoading(true);
      const res = await recipeAPI.list(params);
      const recipeList = res.data.items || res.data;
      setRecipes(recipeList);
      setDisplayRecipes(recipeList);
    } catch (error) {
      console.error('Failed to fetch recipes:', error);
      setDisplayRecipes(defaultRecipes);
    } finally {
      setLoading(false);
    }
  }, [setRecipes, setLoading]);

  const getRecipeFoodType = (index: number) => {
    return FOOD_TYPES[index % FOOD_TYPES.length];
  };

  const getImageUrl = (recipe: any): string | undefined => {
    return recipe.image_url || recipe.cover_image_url;
  };

  const getDifficultyText = (difficulty: string) => {
    if (typeof difficulty === 'string') {
      return difficultyMap[difficulty as keyof typeof difficultyMap] || difficulty;
    }
    return difficulty;
  };

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      {/* Search */}
      <View style={styles.searchBar}>
        <Icon name="search" size={18} color={colors.textHint} />
        <TextInput
          style={styles.searchInput}
          placeholder="搜索食谱..."
          placeholderTextColor={colors.textHint}
          value={searchText}
          onChangeText={setSearchText}
        />
      </View>

      {/* Categories */}
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chipScroll} contentContainerStyle={{ paddingHorizontal: spacing.xxl }}>
        {categories.map((cat) => (
          <TouchableOpacity
            key={cat}
            style={[styles.chip, selectedCategory === cat && styles.chipActive]}
            onPress={() => setSelectedCategory(cat)}
          >
            <Text style={[styles.chipText, selectedCategory === cat && styles.chipTextActive]}>{cat}</Text>
          </TouchableOpacity>
        ))}
      </ScrollView>

      {/* Loading Indicator */}
      {isLoading && (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color={colors.primary} />
        </View>
      )}

      {/* Grid */}
      {!isLoading && (
        <ScrollView contentContainerStyle={styles.grid} showsVerticalScrollIndicator={false}>
          <View style={styles.gridRow}>
            {displayRecipes.map((recipe, i) => (
              <TouchableOpacity
                key={recipe.id}
                style={styles.gridCard}
                activeOpacity={0.8}
                onPress={() => navigation.navigate('RecipeDetail', { recipeId: recipe.id })}
              >
                {getImageUrl(recipe) ? (
                  <View style={{ width: 160, height: 120, borderRadius: 12, overflow: 'hidden' }}>
                    <FoodImage type={getRecipeFoodType(i)} width={160} height={120} borderRadius={12} />
                  </View>
                ) : (
                  <FoodImage type={getRecipeFoodType(i)} width={160} height={120} borderRadius={12} />
                )}
                <Text style={styles.gridTitle} numberOfLines={2}>{recipe.title}</Text>
                <View style={styles.gridMeta}>
                  <Icon name="clock" size={12} color={colors.textHint} />
                  <Text style={styles.gridMetaText}>{recipe.total_time || recipe.time}min</Text>
                  <Text style={styles.gridDifficulty}>{getDifficultyText(recipe.difficulty)}</Text>
                </View>
              </TouchableOpacity>
            ))}
          </View>
        </ScrollView>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.backgroundWarm },
  searchBar: {
    flexDirection: 'row', alignItems: 'center', marginHorizontal: spacing.xxl, marginTop: 12,
    backgroundColor: colors.surface, borderRadius: borderRadius.lg, paddingHorizontal: 16, height: 48,
    shadowColor: '#000', shadowOpacity: 0.04, shadowRadius: 6, shadowOffset: { width: 0, height: 2 }, elevation: 2,
  },
  searchInput: { flex: 1, fontSize: 15, color: colors.textPrimary, marginLeft: 10 },
  chipScroll: { marginTop: 16, marginBottom: 8, maxHeight: 48 },
  chip: { paddingHorizontal: 18, paddingVertical: 8, borderRadius: 20, backgroundColor: colors.surface, marginRight: 10, borderWidth: 1, borderColor: colors.borderLight },
  chipActive: { backgroundColor: colors.primary, borderColor: colors.primary },
  chipText: { fontSize: 14, color: colors.textSecondary, fontWeight: '500' },
  chipTextActive: { color: '#fff' },
  loadingContainer: { flex: 1, justifyContent: 'center', alignItems: 'center' },
  grid: { paddingHorizontal: spacing.xxl, paddingBottom: 120, paddingTop: 8 },
  gridRow: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' },
  gridCard: { width: '48%', marginBottom: 20 },
  gridTitle: { fontSize: 14, fontWeight: '600', color: colors.textPrimary, marginTop: 10, marginBottom: 6 },
  gridMeta: { flexDirection: 'row', alignItems: 'center', gap: 4 },
  gridMetaText: { fontSize: 12, color: colors.textHint },
  gridDifficulty: { fontSize: 12, color: colors.textHint, marginLeft: 8 },
});
