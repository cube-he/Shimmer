import React, { useState, useEffect } from 'react';
import {
  View, Text, StyleSheet, ScrollView, TouchableOpacity, ActivityIndicator, Alert, Modal,
  TextInput,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { colors, spacing, borderRadius } from '../theme';
import { Icon, FoodImage, Stepper } from '../components';
import { recipeAPI, shoppingListAPI, favoritesAPI, notesAPI } from '../services/api';
import { RecipeNote } from '../types';

const mockRecipe = {
  id: 0,
  title: '秘制牛油果烤鸡沙拉',
  total_time: 30, difficulty: 'medium', source: '食光 AI 制作',
  tags: ['被添加到午餐', '食光 AI 推荐'],
  mainIngredients: [
    { name: '鸡胸胸肉', icon: '🍗', amount: '300g' },
    { name: '熟成牛油果', amount: '1个' },
    { name: '樱桃番茄', amount: '10颗' },
  ],
  seasonings: [
    { name: '特级初榨橄榄油', amount: '2勺' },
    { name: '现磨黑胡椒', amount: '适量' },
  ],
  steps: [
    { num: 1, text: '鸡胸肉洗净擦干，横向剖开成薄片，均匀撒上许盐、黑胡椒及1/2勺橄榄油，腌制5-10分钟。', time: 10, tip: '' },
    { num: 2, text: '平底锅中火加热，放入鸡胸肉，每面煎约3-4分钟直到表面金黄且中心熟透。取出静置2分钟后切块。', time: 8, tip: '静置可以让肉汁回流，切开时不会流失水分，保持口感嫩滑' },
    { num: 3, text: '牛油果切片，番茄对半切。在大碗中混合生菜底，放上鸡肉和配菜，淋上剩余橄榄油和柠檬汁即可。', time: 5, tip: '' },
  ],
};

const difficultyMap = {
  'easy': '简单',
  'medium': '中等',
  'hard': '困难',
};

export default function RecipeDetailScreen({ navigation, route }: any) {
  const insets = useSafeAreaInsets();
  const recipeId = route.params?.recipeId;

  const [recipe, setRecipe] = useState<any>(mockRecipe);
  const [servings, setServings] = useState(2);
  const [activeTab, setActiveTab] = useState<'ingredients' | 'steps' | 'notes'>('ingredients');
  const [isLoading, setIsLoading] = useState(true);
  const [isFavorited, setIsFavorited] = useState(false);
  const [notes, setNotes] = useState<RecipeNote[]>([]);
  const [notesLoading, setNotesLoading] = useState(false);
  const [noteModalVisible, setNoteModalVisible] = useState(false);
  const [noteContent, setNoteContent] = useState('');
  const [submittingNote, setSubmittingNote] = useState(false);

  useEffect(() => {
    if (recipeId) {
      fetchRecipe(recipeId);
      checkFavorited(recipeId);
    } else {
      setIsLoading(false);
    }
  }, [recipeId]);

  useEffect(() => {
    if (activeTab === 'notes') {
      fetchNotes();
    }
  }, [activeTab]);

  const fetchRecipe = async (id: number) => {
    try {
      setIsLoading(true);
      const res = await recipeAPI.get(id);
      setRecipe(res.data);
    } catch (error) {
      console.error('Failed to fetch recipe:', error);
      setRecipe(mockRecipe);
    } finally {
      setIsLoading(false);
    }
  };

  const checkFavorited = async (id: number) => {
    try {
      const res = await favoritesAPI.check(id);
      setIsFavorited(res.data.is_favorited);
    } catch (error) {
      console.error('Failed to check favorite:', error);
    }
  };

  const handleToggleFavorite = async () => {
    try {
      await favoritesAPI.toggle(recipe.id);
      setIsFavorited(!isFavorited);
    } catch (error) {
      console.error('Failed to toggle favorite:', error);
      Alert.alert('错误', '操作失败，请重试');
    }
  };

  const handleAddToShoppingList = async () => {
    try {
      await shoppingListAPI.generateFromPlan({
        recipe_id: recipe.id,
        servings: servings,
      });
      Alert.alert('成功', '已添加到购物清单');
    } catch (error) {
      console.error('Failed to add to shopping list:', error);
      Alert.alert('错误', '添加失败，请重试');
    }
  };

  const handleStartCooking = () => {
    navigation.navigate('CookingMode', { recipeId: recipe.id });
  };

  const fetchNotes = async () => {
    try {
      setNotesLoading(true);
      const res = await notesAPI.list(recipe.id);
      setNotes(res.data.items || res.data);
    } catch (error) {
      console.error('Failed to fetch notes:', error);
      setNotes([]);
    } finally {
      setNotesLoading(false);
    }
  };

  const handleCreateNote = async () => {
    if (!noteContent.trim()) {
      Alert.alert('提示', '请输入笔记内容');
      return;
    }

    try {
      setSubmittingNote(true);
      await notesAPI.create(recipe.id, { content: noteContent });
      setNoteContent('');
      setNoteModalVisible(false);
      fetchNotes();
      Alert.alert('成功', '笔记已保存');
    } catch (error) {
      console.error('Failed to create note:', error);
      Alert.alert('错误', '保存失败，请重试');
    } finally {
      setSubmittingNote(false);
    }
  };

  const scaleAmount = (amount: string, multiplier: number): string => {
    const match = amount.match(/^(\d+(?:\.\d+)?)(.*)/);
    if (match) {
      const num = parseFloat(match[1]);
      const unit = match[2];
      const scaled = (num * multiplier / 2).toFixed(1);
      return `${scaled}${unit}`;
    }
    return amount;
  };

  const getDifficultyText = (difficulty: string) => {
    return difficultyMap[difficulty as keyof typeof difficultyMap] || difficulty;
  };

  if (isLoading) {
    return (
      <View style={[styles.container, { justifyContent: 'center', alignItems: 'center' }]}>
        <ActivityIndicator size="large" color={colors.primary} />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <ScrollView bounces={false} showsVerticalScrollIndicator={false}>
        {/* Hero */}
        <View style={styles.hero}>
          <FoodImage type="chicken" width={390} height={360} borderRadius={0} />
          <View style={[styles.heroOverlay, { paddingTop: insets.top }]}>
            <View style={styles.heroNav}>
              <TouchableOpacity style={styles.heroBtn} onPress={() => navigation.goBack()}>
                <Icon name="chevron-left" size={22} color="#fff" />
              </TouchableOpacity>
              <View style={styles.heroRight}>
                <TouchableOpacity style={styles.heroBtn}><Icon name="share" size={20} color="#fff" /></TouchableOpacity>
                <TouchableOpacity
                  style={styles.heroBtn}
                  onPress={handleToggleFavorite}
                >
                  <Icon name={isFavorited ? "heart-fill" : "heart"} size={20} color="#fff" />
                </TouchableOpacity>
              </View>
            </View>
          </View>
          <View style={styles.heroBottom}>
            <View style={styles.tagsRow}>
              {recipe.tags && recipe.tags.map((tag: string, i: number) => (
                <View key={i} style={[styles.heroTag, i === 0 ? styles.heroTagGreen : styles.heroTagGlass]}>
                  <Text style={[styles.heroTagText, i === 0 ? { color: colors.success } : { color: '#fff' }]}>{tag}</Text>
                </View>
              ))}
            </View>
            <Text style={styles.heroTitle}>{recipe.title}</Text>
          </View>
        </View>

        {/* Info Bar */}
        <View style={styles.infoBar}>
          {[
            { icon: 'clock', text: `${recipe.total_time}分钟` },
            { icon: 'star', text: getDifficultyText(recipe.difficulty) },
            { icon: 'map-pin', text: recipe.source || '食光' },
          ].map((item, i) => (
            <View key={i} style={styles.infoItem}>
              <Icon name={item.icon} size={16} color={colors.textHint} />
              <Text style={styles.infoText}>{item.text}</Text>
            </View>
          ))}
        </View>

        {/* Servings */}
        <View style={styles.servingsRow}>
          <Icon name="user" size={16} color={colors.textSecondary} />
          <Text style={styles.servingsLabel}>烹饪份量</Text>
          <View style={{ flex: 1 }} />
          <Stepper value={servings} onIncrement={() => setServings(s => s + 1)} onDecrement={() => setServings(s => Math.max(s - 1, 1))} />
        </View>

        {/* Tabs */}
        <View style={styles.tabs}>
          {[
            { key: 'ingredients', label: '食材清单' },
            { key: 'steps', label: '制作步骤' },
            { key: 'notes', label: '食光笔记' },
          ].map((tab) => (
            <TouchableOpacity
              key={tab.key}
              style={[styles.tab, activeTab === tab.key && styles.tabActive]}
              onPress={() => setActiveTab(tab.key as any)}
            >
              <Text style={[styles.tabText, activeTab === tab.key && styles.tabTextActive]}>{tab.label}</Text>
            </TouchableOpacity>
          ))}
        </View>

        {/* Content */}
        <View style={styles.tabContent}>
          {activeTab === 'ingredients' && (
            <>
              <Text style={styles.sectionTitle}>主料 / MAIN</Text>
              {recipe.mainIngredients && recipe.mainIngredients.map((ing: any, i: number) => (
                <View key={i} style={[styles.ingredientRow, i % 2 === 0 && styles.ingredientRowAlt]}>
                  <Text style={styles.ingredientName}>{ing.name}</Text>
                  <Text style={styles.ingredientAmount}>{scaleAmount(ing.amount, servings)}</Text>
                </View>
              ))}
              <Text style={[styles.sectionTitle, { marginTop: 20 }]}>辅料 / SEASONING</Text>
              {recipe.seasonings && recipe.seasonings.map((ing: any, i: number) => (
                <View key={i} style={[styles.ingredientRow, i % 2 === 0 && styles.ingredientRowAlt]}>
                  <Text style={styles.ingredientName}>{ing.name}</Text>
                  <Text style={styles.ingredientAmount}>{scaleAmount(ing.amount, servings)}</Text>
                </View>
              ))}
            </>
          )}
          {activeTab === 'steps' && (
            <>
              {recipe.steps && recipe.steps.map((step: any) => (
                <View key={step.num} style={styles.stepItem}>
                  <View style={styles.stepNumCircle}>
                    <Text style={styles.stepNumText}>{step.num}</Text>
                  </View>
                  <View style={styles.stepContent}>
                    {step.time > 0 && (
                      <View style={styles.stepTimeBadge}>
                        <Icon name="clock" size={12} color={colors.primary} />
                        <Text style={styles.stepTimeText}>{step.time}分钟</Text>
                      </View>
                    )}
                    <Text style={styles.stepText}>{step.text}</Text>
                    {step.tip ? (
                      <View style={styles.tipBox}>
                        <Text style={styles.tipLabel}>食光小贴士</Text>
                        <Text style={styles.tipText}>{step.tip}</Text>
                      </View>
                    ) : null}
                  </View>
                </View>
              ))}
            </>
          )}
          {activeTab === 'notes' && (
            <>
              {notesLoading ? (
                <View style={styles.notesEmpty}>
                  <ActivityIndicator size="large" color={colors.primary} />
                </View>
              ) : notes.length === 0 ? (
                <View style={styles.notesEmpty}>
                  <Icon name="edit" size={32} color={colors.textHint} />
                  <Text style={styles.notesEmptyText}>还没有笔记，做菜时记录心得吧</Text>
                </View>
              ) : (
                <View>
                  {notes.map((note) => (
                    <View key={note.id} style={styles.noteCard}>
                      <View style={styles.noteHeader}>
                        {note.user_avatar && (
                          <FoodImage type="avatar" width={32} height={32} borderRadius={16} />
                        )}
                        <View style={{ flex: 1 }}>
                          <Text style={styles.noteAuthor}>{note.user_nickname || '匿名用户'}</Text>
                          <Text style={styles.noteDate}>{new Date(note.created_at).toLocaleDateString()}</Text>
                        </View>
                        {note.rating && (
                          <View style={styles.noteRating}>
                            {[...Array(5)].map((_, i) => (
                              <Icon key={i} name={i < note.rating ? 'star-fill' : 'star'} size={12} color={colors.warning} />
                            ))}
                          </View>
                        )}
                      </View>
                      <Text style={styles.noteContent}>{note.content}</Text>
                      {note.actual_cook_time && (
                        <Text style={styles.noteDetail}>实际耗时: {note.actual_cook_time}分钟</Text>
                      )}
                    </View>
                  ))}
                </View>
              )}
            </>
          )}
        </View>
      </ScrollView>

      {/* Bottom CTA */}
      <View style={[styles.bottomBar, { paddingBottom: insets.bottom + 12 }]}>
        {activeTab === 'notes' ? (
          <TouchableOpacity
            style={[styles.bottomFilled, { flex: 1 }]}
            activeOpacity={0.8}
            onPress={() => setNoteModalVisible(true)}
          >
            <Icon name="edit" size={18} color="#fff" />
            <Text style={styles.bottomFilledText}>写笔记</Text>
          </TouchableOpacity>
        ) : (
          <>
            <TouchableOpacity
              style={styles.bottomOutlined}
              onPress={handleAddToShoppingList}
            >
              <Text style={styles.bottomOutlinedText}>加入食光清单</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={styles.bottomFilled}
              activeOpacity={0.8}
              onPress={handleStartCooking}
            >
              <Text style={styles.bottomFilledText}>开启食光烹饪</Text>
            </TouchableOpacity>
          </>
        )}
      </View>

      {/* Note Modal */}
      <Modal
        visible={noteModalVisible}
        animationType="slide"
        transparent={true}
        onRequestClose={() => setNoteModalVisible(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={[styles.modalContent, { paddingTop: insets.top }]}>
            <View style={styles.modalHeader}>
              <TouchableOpacity onPress={() => setNoteModalVisible(false)}>
                <Icon name="chevron-left" size={24} color={colors.textPrimary} />
              </TouchableOpacity>
              <Text style={styles.modalTitle}>写笔记</Text>
              <TouchableOpacity
                onPress={handleCreateNote}
                disabled={submittingNote}
              >
                <Text style={[styles.modalSubmit, submittingNote && { opacity: 0.5 }]}>
                  {submittingNote ? '保存中...' : '保存'}
                </Text>
              </TouchableOpacity>
            </View>
            <TextInput
              style={styles.noteInput}
              placeholder="记录做菜心得、技巧、改进之处..."
              placeholderTextColor={colors.textHint}
              multiline={true}
              textAlignVertical="top"
              value={noteContent}
              onChangeText={setNoteContent}
              maxLength={1000}
              editable={!submittingNote}
            />
            <Text style={styles.charCount}>{noteContent.length}/1000</Text>
          </View>
        </View>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.backgroundWarm },
  hero: { height: 360, position: 'relative' },
  heroOverlay: { position: 'absolute', top: 0, left: 0, right: 0, zIndex: 2 },
  heroNav: { flexDirection: 'row', justifyContent: 'space-between', paddingHorizontal: 16, paddingTop: 8 },
  heroRight: { flexDirection: 'row', gap: 8 },
  heroBtn: { width: 40, height: 40, borderRadius: 20, backgroundColor: 'rgba(0,0,0,0.25)', alignItems: 'center', justifyContent: 'center' },
  heroBottom: { position: 'absolute', bottom: 0, left: 0, right: 0, padding: 24, paddingBottom: 20, zIndex: 2 },
  tagsRow: { flexDirection: 'row', gap: 8, marginBottom: 8 },
  heroTag: { paddingHorizontal: 12, paddingVertical: 4, borderRadius: 12 },
  heroTagGreen: { backgroundColor: colors.successLight },
  heroTagGlass: { backgroundColor: 'rgba(255,255,255,0.2)' },
  heroTagText: { fontSize: 12, fontWeight: '500' },
  heroTitle: { fontSize: 26, fontWeight: '700', color: '#fff', textShadowColor: 'rgba(0,0,0,0.4)', textShadowRadius: 6, textShadowOffset: { width: 0, height: 2 } },
  infoBar: { flexDirection: 'row', justifyContent: 'space-around', paddingVertical: 20, borderBottomWidth: 1, borderBottomColor: colors.borderLight },
  infoItem: { flexDirection: 'row', alignItems: 'center', gap: 6 },
  infoText: { fontSize: 13, color: colors.textSecondary },
  servingsRow: { flexDirection: 'row', alignItems: 'center', paddingHorizontal: 24, paddingVertical: 16, gap: 8 },
  servingsLabel: { fontSize: 15, color: colors.textSecondary },
  tabs: { flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: colors.borderLight, paddingHorizontal: 24 },
  tab: { flex: 1, paddingVertical: 14, alignItems: 'center' },
  tabActive: { borderBottomWidth: 2.5, borderBottomColor: colors.primary },
  tabText: { fontSize: 15, color: colors.textHint, fontWeight: '500' },
  tabTextActive: { color: colors.primary, fontWeight: '600' },
  tabContent: { padding: 24, paddingBottom: 120 },
  sectionTitle: { fontSize: 13, fontWeight: '600', color: colors.textHint, letterSpacing: 1, marginBottom: 12 },
  ingredientRow: { flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 14, paddingHorizontal: 16, borderRadius: borderRadius.sm },
  ingredientRowAlt: { backgroundColor: colors.backgroundWarm },
  ingredientName: { fontSize: 15, color: colors.textPrimary },
  ingredientAmount: { fontSize: 15, color: colors.textSecondary },
  stepItem: { flexDirection: 'row', marginBottom: 24, gap: 16 },
  stepNumCircle: { width: 28, height: 28, borderRadius: 14, backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center', marginTop: 2 },
  stepNumText: { fontSize: 14, fontWeight: '700', color: '#fff' },
  stepContent: { flex: 1 },
  stepTimeBadge: { flexDirection: 'row', alignItems: 'center', gap: 4, backgroundColor: colors.primaryLight + '12', alignSelf: 'flex-start', paddingHorizontal: 10, paddingVertical: 3, borderRadius: 10, marginBottom: 8 },
  stepTimeText: { fontSize: 12, fontWeight: '600', color: colors.primary },
  stepText: { fontSize: 15, color: colors.textPrimary, lineHeight: 24 },
  tipBox: { marginTop: 12, backgroundColor: colors.warningLight, borderRadius: borderRadius.sm, padding: 14 },
  tipLabel: { fontSize: 12, fontWeight: '600', color: colors.warning, marginBottom: 4 },
  tipText: { fontSize: 13, color: colors.textSecondary, lineHeight: 20 },
  notesEmpty: { alignItems: 'center', paddingVertical: 60, gap: 12 },
  notesEmptyText: { fontSize: 14, color: colors.textHint },
  noteCard: { backgroundColor: '#fff', borderRadius: borderRadius.md, padding: 16, marginBottom: 12 },
  noteHeader: { flexDirection: 'row', alignItems: 'center', marginBottom: 12, gap: 8 },
  noteAuthor: { fontSize: 14, fontWeight: '600', color: colors.textPrimary },
  noteDate: { fontSize: 12, color: colors.textHint, marginTop: 2 },
  noteRating: { flexDirection: 'row', gap: 2 },
  noteContent: { fontSize: 14, color: colors.textSecondary, lineHeight: 20 },
  noteDetail: { fontSize: 12, color: colors.textHint, marginTop: 8 },
  bottomBar: {
    position: 'absolute', bottom: 0, left: 0, right: 0, flexDirection: 'row', gap: 12,
    paddingHorizontal: 24, paddingTop: 12, backgroundColor: colors.surface,
    borderTopWidth: 1, borderTopColor: colors.borderLight,
  },
  bottomOutlined: { flex: 1, height: 50, borderRadius: borderRadius.lg, borderWidth: 1.5, borderColor: colors.primary, alignItems: 'center', justifyContent: 'center' },
  bottomOutlinedText: { fontSize: 15, fontWeight: '600', color: colors.primary },
  bottomFilled: {
    flex: 1, height: 50, borderRadius: borderRadius.lg, backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center',
    shadowColor: colors.primary, shadowOpacity: 0.3, shadowRadius: 8, shadowOffset: { width: 0, height: 4 }, elevation: 4,
    flexDirection: 'row', gap: 6,
  },
  bottomFilledText: { fontSize: 15, fontWeight: '600', color: '#fff' },
  modalOverlay: { flex: 1, backgroundColor: 'rgba(0,0,0,0.5)' },
  modalContent: { flex: 1, backgroundColor: colors.surface },
  modalHeader: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 16, paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: colors.borderLight },
  modalTitle: { fontSize: 17, fontWeight: '600', color: colors.textPrimary },
  modalSubmit: { fontSize: 15, fontWeight: '600', color: colors.primary },
  noteInput: { flex: 1, paddingHorizontal: 16, paddingVertical: 16, fontSize: 15, color: colors.textPrimary, textAlignVertical: 'top' },
  charCount: { fontSize: 12, color: colors.textHint, paddingHorizontal: 16, paddingBottom: 16 },
});
