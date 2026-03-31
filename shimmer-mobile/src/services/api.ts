/**
 * 食光 API 客户端
 */
import axios from 'axios';
import AsyncStorage from '@react-native-async-storage/async-storage';

// ============================================================
// 开发环境: 修改下面的 IP 为你电脑的局域网 IP
// 查看方法: Windows 终端输入 ipconfig，找 "IPv4 地址"
// 例如: 192.168.1.100 → 改为 'http://192.168.1.100:8000/api/v1'
// 注意: localhost 在手机上无法访问电脑，必须用局域网 IP
// ============================================================
const DEV_API_URL = 'http://192.168.1.100:8000/api/v1';

const API_BASE_URL = __DEV__ ? DEV_API_URL : 'https://api.shimmer.app/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - 添加 Token
api.interceptors.request.use(async (config) => {
  const token = await AsyncStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor - 处理 401
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      // 尝试刷新 Token
      const refreshToken = await AsyncStorage.getItem('refresh_token');
      if (refreshToken) {
        try {
          const res = await axios.post(`${API_BASE_URL}/auth/refresh`, {
            refresh_token: refreshToken,
          });
          await AsyncStorage.setItem('access_token', res.data.access_token);
          await AsyncStorage.setItem('refresh_token', res.data.refresh_token);
          error.config.headers.Authorization = `Bearer ${res.data.access_token}`;
          return api.request(error.config);
        } catch {
          await AsyncStorage.multiRemove(['access_token', 'refresh_token']);
        }
      }
    }
    return Promise.reject(error);
  }
);

export default api;

// ===== Auth API =====
export const authAPI = {
  sendCode: (phone: string) => api.post('/auth/send-code', { phone }),
  login: (phone: string, code: string) => api.post('/auth/login', { phone, code }),
  refresh: (refreshToken: string) => api.post('/auth/refresh', { refresh_token: refreshToken }),
};

// ===== User API =====
export const userAPI = {
  getMe: () => api.get('/users/me'),
  updateMe: (data: any) => api.put('/users/me', data),
  updatePreferences: (data: any) => api.put('/users/me/preferences', data),
  uploadAvatar: (formData: FormData) => api.post('/users/me/avatar', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
};

// ===== Recipe API =====
export const recipeAPI = {
  list: (params?: any) => api.get('/recipes', { params }),
  get: (id: number) => api.get(`/recipes/${id}`),
  create: (data: any) => api.post('/recipes', data),
  update: (id: number, data: any) => api.put(`/recipes/${id}`, data),
  delete: (id: number) => api.delete(`/recipes/${id}`),
  markCooked: (id: number) => api.post(`/recipes/${id}/cook`),
  toggleFavorite: (id: number) => api.post(`/recipes/${id}/favorite`),
};

// ===== Meal Plan API =====
export const mealPlanAPI = {
  getCurrent: () => api.get('/meal-plans/current'),
  get: (id: number) => api.get(`/meal-plans/${id}`),
  addItem: (planId: number, data: any) => api.post(`/meal-plans/${planId}/items`, data),
  updateItem: (itemId: number, data: any) => api.put(`/meal-plans/items/${itemId}`, data),
  deleteItem: (itemId: number) => api.delete(`/meal-plans/items/${itemId}`),
};

// ===== Shopping List API =====
export const shoppingListAPI = {
  getActive: () => api.get('/shopping-lists/active'),
  create: (data: any) => api.post('/shopping-lists', data),
  addItem: (listId: number, data: any) => api.post(`/shopping-lists/${listId}/items`, data),
  updateItem: (itemId: number, data: any) => api.put(`/shopping-lists/items/${itemId}`, data),
  deleteItem: (itemId: number) => api.delete(`/shopping-lists/items/${itemId}`),
  generateFromPlan: (data: any) => api.post('/shopping-lists/generate-from-plan', data),
};

// ===== AI API =====
export const aiAPI = {
  recommend: (data: any) => api.post('/ai/recommend', data),
  parseRecipe: (data: any) => api.post('/ai/parse-recipe', data),
  analyzeNutrition: (data: any) => api.post('/ai/nutrition-analysis', data),
};

// ===== Favorites API =====
export const favoritesAPI = {
  toggle: (recipeId: number) => api.post(`/favorites/${recipeId}`),
  list: (params?: any) => api.get('/favorites', { params }),
  check: (recipeId: number) => api.get(`/favorites/check/${recipeId}`),
};

// ===== Notes API =====
export const notesAPI = {
  create: (recipeId: number, data: any) => api.post(`/notes/${recipeId}`, data),
  list: (recipeId: number, params?: any) => api.get(`/notes/${recipeId}`, { params }),
  myNotes: (recipeId: number) => api.get(`/notes/my/${recipeId}`),
  update: (noteId: number, data: any) => api.put(`/notes/${noteId}`, data),
  delete: (noteId: number) => api.delete(`/notes/${noteId}`),
};

// ===== Cooking API =====
export const cookingAPI = {
  getSteps: (recipeId: number) => api.get(`/cooking/${recipeId}/steps`),
  // WebSocket URL helper
  getWsUrl: (recipeId: number) => {
    const baseUrl = api.defaults.baseURL?.replace(/^http/, 'ws') || 'ws://localhost:8000/api/v1';
    return `${baseUrl}/cooking/${recipeId}/ws`;
  },
};

// ===== Export API =====
export const exportAPI = {
  recipes: (format: string = 'json') => api.get('/export/recipes', { params: { format }, responseType: 'blob' }),
  mealPlan: (planId?: number) => api.get('/export/meal-plan', { params: planId ? { plan_id: planId } : {}, responseType: 'blob' }),
  shoppingList: (listId?: number) => api.get('/export/shopping-list', { params: listId ? { list_id: listId } : {}, responseType: 'blob' }),
};
