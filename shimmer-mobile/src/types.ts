/**
 * 全局类型定义
 */

// 用户
export interface User {
  id: number;
  phone: string;
  nickname: string;
  avatar_url: string;
  bio: string;
  taste_preferences: string[];
  dietary_restrictions: string[];
  allergens: string[];
  cuisine_preferences: string[];
  cooking_skill_level: string;
  default_servings: number;
  is_vip: boolean;
}

// 食材
export interface Ingredient {
  id: number;
  name: string;
  amount: string;
  unit: string;
  category: 'main' | 'seasoning';
  is_optional: boolean;
  substitute: string;
}

// 烹饪步骤
export interface CookingStep {
  id: number;
  step_number: number;
  instruction: string;
  image_url: string;
  duration: number;
  tip: string;
  ai_enhanced: boolean;
  ai_tip: string;
}

// 食谱
export interface Recipe {
  id: number;
  author_id: number;
  title: string;
  description: string;
  cover_image_url: string;
  category: string;
  tags: string;
  cuisine_type: string;
  prep_time: number;
  cook_time: number;
  total_time: number;
  servings: number;
  difficulty: 'easy' | 'medium' | 'hard';
  calories: number;
  protein: number;
  carbs: number;
  fat: number;
  fiber: number;
  source: string;
  ai_recommendation_reason: string;
  is_public: boolean;
  view_count: number;
  cook_count: number;
  favorite_count: number;
  ingredients: Ingredient[];
  steps: CookingStep[];
  created_at: string;
}

// 膳食计划
export interface MealPlanItem {
  id: number;
  recipe_id: number;
  plan_date: string;
  meal_type: 'breakfast' | 'lunch' | 'dinner' | 'snack';
  is_completed: boolean;
  recipe_title: string;
  recipe_cover: string;
  recipe_time: number;
}

export interface MealPlan {
  id: number;
  week_start: string;
  week_end: string;
  servings: number;
  items: MealPlanItem[];
  total_calories: number;
  total_recipes: number;
}

// 购物清单
export interface ShoppingListItem {
  id: number;
  name: string;
  amount: string;
  unit: string;
  category: string;
  is_purchased: boolean;
  note: string;
}

export interface ShoppingList {
  id: number;
  name: string;
  is_active: boolean;
  items: ShoppingListItem[];
  total_items: number;
  purchased_items: number;
}

// === Favorites ===
export interface UserFavorite {
  id: number;
  user_id: number;
  recipe_id: number;
  created_at: string;
  recipe_title?: string;
  recipe_cover?: string;
  recipe_total_time?: number;
}

// === Notes ===
export interface RecipeNote {
  id: number;
  user_id: number;
  recipe_id: number;
  content: string;
  rating?: number;
  image_urls: string;
  actual_cook_time?: number;
  actual_servings?: number;
  difficulty_feedback?: 'easier' | 'same' | 'harder';
  is_public: boolean;
  created_at: string;
  updated_at: string;
  user_nickname?: string;
  user_avatar?: string;
}

// === Cooking Mode ===
export interface CookingState {
  type: 'state';
  recipe_id: number;
  current_step: number;
  total_steps: number;
  step: {
    step_number: number;
    instruction: string;
    duration: number;
    tip: string;
  } | null;
  timer_running: boolean;
  timer_remaining: number;
  is_paused: boolean;
  completed_steps: number[];
  progress: number;
}

// 导航
export type RootStackParamList = {
  Login: undefined;
  Onboarding: undefined;
  MainTabs: undefined;
  AIRecommendations: undefined;
  RecipeDetail: { recipeId: number };
  RecipeInput: undefined;
  CookingMode: { recipeId: number };
};

export type MainTabParamList = {
  Home: undefined;
  Recipes: undefined;
  Add: undefined;
  ShoppingList: undefined;
  Settings: undefined;
};
