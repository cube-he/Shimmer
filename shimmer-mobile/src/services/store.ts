/**
 * 全局状态管理 (Zustand)
 */
import { create } from 'zustand';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { User, Recipe, MealPlan, ShoppingList } from '../types';

// ===== Auth Store =====
interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  setUser: (user: User | null) => void;
  setAuthenticated: (value: boolean) => void;
  logout: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: true,
  setUser: (user) => set({ user, isAuthenticated: !!user }),
  setAuthenticated: (value) => set({ isAuthenticated: value }),
  logout: async () => {
    await AsyncStorage.multiRemove(['access_token', 'refresh_token']);
    set({ user: null, isAuthenticated: false });
  },
}));

// ===== Recipe Store =====
interface RecipeState {
  recipes: Recipe[];
  currentRecipe: Recipe | null;
  isLoading: boolean;
  setRecipes: (recipes: Recipe[]) => void;
  setCurrentRecipe: (recipe: Recipe | null) => void;
  setLoading: (value: boolean) => void;
}

export const useRecipeStore = create<RecipeState>((set) => ({
  recipes: [],
  currentRecipe: null,
  isLoading: false,
  setRecipes: (recipes) => set({ recipes }),
  setCurrentRecipe: (recipe) => set({ currentRecipe: recipe }),
  setLoading: (value) => set({ isLoading: value }),
}));

// ===== Meal Plan Store =====
interface MealPlanState {
  currentPlan: MealPlan | null;
  servings: number;
  setPlan: (plan: MealPlan | null) => void;
  setServings: (servings: number) => void;
}

export const useMealPlanStore = create<MealPlanState>((set) => ({
  currentPlan: null,
  servings: 2,
  setPlan: (plan) => set({ currentPlan: plan }),
  setServings: (servings) => set({ servings }),
}));

// ===== Shopping List Store =====
interface ShoppingListState {
  activeList: ShoppingList | null;
  setActiveList: (list: ShoppingList | null) => void;
  toggleItem: (itemId: number) => void;
}

export const useShoppingListStore = create<ShoppingListState>((set) => ({
  activeList: null,
  setActiveList: (list) => set({ activeList: list }),
  toggleItem: (itemId) => set((state) => {
    if (!state.activeList) return state;
    return {
      activeList: {
        ...state.activeList,
        items: state.activeList.items.map((item) =>
          item.id === itemId ? { ...item, is_purchased: !item.is_purchased } : item
        ),
      },
    };
  }),
}));
