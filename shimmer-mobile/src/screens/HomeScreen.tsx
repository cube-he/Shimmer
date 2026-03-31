import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { colors, spacing, borderRadius, layout } from '../theme';
import { Icon, Card, Stepper } from '../components';
import { useAuthStore, useMealPlanStore, useShoppingListStore } from '../services/store';
import { mealPlanAPI, shoppingListAPI } from '../services/api';

export default function HomeScreen({ navigation }: any) {
  const insets = useSafeAreaInsets();
  const { user } = useAuthStore();
  const { currentPlan, servings, setPlan, setServings } = useMealPlanStore();
  const { activeList, setActiveList } = useShoppingListStore();
  const [loading, setLoading] = useState(true);
  const [weekDays, setWeekDays] = useState<any[]>([]);

  useEffect(() => {
    initializeData();
  }, []);

  const initializeData = async () => {
    try {
      // Generate current week's days
      const today = new Date();
      const dayOfWeek = today.getDay();
      const startOfWeek = new Date(today);
      startOfWeek.setDate(today.getDate() - (dayOfWeek === 0 ? 6 : dayOfWeek - 1));

      const days = [];
      const dayLabels = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'];

      for (let i = 0; i < 7; i++) {
        const date = new Date(startOfWeek);
        date.setDate(startOfWeek.getDate() + i);
        days.push({
          label: dayLabels[i],
          num: date.getDate(),
          hasMeal: false,
          isToday: date.toDateString() === today.toDateString(),
        });
      }
      setWeekDays(days);

      // Fetch meal plan
      const mealPlanRes = await mealPlanAPI.getCurrent();
      setPlan(mealPlanRes.data);

      // Fetch shopping list
      const shoppingListRes = await shoppingListAPI.getActive();
      setActiveList(shoppingListRes.data);
    } catch (error) {
      console.error('Failed to load home data:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = () => {
    const today = new Date();
    const month = today.getMonth() + 1;
    const date = today.getDate();
    const dayOfWeek = today.getDay();
    const dayLabels = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六'];
    return `${month}月${date}日 ${dayLabels[dayOfWeek]}`;
  };

  const getMealPlanStats = () => {
    if (!currentPlan) {
      return { itemCount: 0, totalTime: 0 };
    }
    const itemCount = currentPlan.items?.length || 0;
    const totalTime = currentPlan.items?.reduce((sum: number, item: any) => sum + (item.recipe_time || 0), 0) || 0;
    return { itemCount, totalTime };
  };

  const getShoppingListCount = () => {
    if (!activeList) return 0;
    return activeList.items?.length || 0;
  };

  const stats = getMealPlanStats();
  const shoppingCount = getShoppingListCount();
  const userName = user?.nickname || '朋友';

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      <ScrollView contentContainerStyle={styles.scrollContent} showsVerticalScrollIndicator={false}>
        {/* Header */}
        <View style={styles.header}>
          <View style={styles.headerLeft}>
            <View style={styles.avatar}>
              <Icon name="user" size={20} color={colors.textHint} />
            </View>
            <View style={styles.headerText}>
              <Text style={styles.dateText}>{formatDate()}</Text>
              <Text style={styles.greeting}>食光：{userName}，今天想吃什么？</Text>
            </View>
          </View>
          <TouchableOpacity style={styles.calendarBtn}>
            <Icon name="calendar" size={20} color={colors.textPrimary} />
          </TouchableOpacity>
        </View>

        {/* Calendar Strip */}
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.calendarStrip} contentContainerStyle={{ paddingHorizontal: spacing.xxl }}>
          {weekDays.map((day, i) => (
            <View key={i} style={[styles.dayPill, day.isToday && styles.dayPillActive]}>
              <Text style={[styles.dayLabel, day.isToday && styles.dayLabelActive]}>{day.label}</Text>
              <Text style={[styles.dayNum, day.isToday && styles.dayNumActive]}>{day.num}</Text>
              {day.hasMeal && !day.isToday && <View style={styles.mealDot} />}
            </View>
          ))}
        </ScrollView>

        {/* Empty State or Content */}
        {!currentPlan || stats.itemCount === 0 ? (
          <View style={styles.emptySection}>
            <View style={styles.decorCircleTopRight} />
            <View style={styles.plateContainer}>
              <View style={styles.plateCircle}>
                <View style={styles.plateInner}>
                  <Icon name="utensils" size={36} color={colors.textHint} />
                </View>
              </View>
              <View style={styles.removeBtn}>
                <Icon name="chopsticks" size={16} color="#fff" />
              </View>
            </View>
            <Text style={styles.emptyTitle}>还没选今天的菜哦!</Text>
            <Text style={styles.emptySubtitle}>快去菜谱看看，或者让 AI 为你灵感一现</Text>

            {/* CTA Buttons */}
            <View style={styles.ctaRow}>
              <TouchableOpacity style={styles.ctaOutlined}>
                <Icon name="dice" size={18} color={colors.textPrimary} />
                <Text style={styles.ctaOutlinedText}>随机来一{'\n'}个</Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={styles.ctaFilled}
                onPress={() => navigation.navigate('AIRecommendations')}
                activeOpacity={0.8}
              >
                <Icon name="sparkle" size={18} color="#fff" />
                <Text style={styles.ctaFilledText}>AI帮我选</Text>
              </TouchableOpacity>
            </View>
            <View style={styles.decorCircleBottomLeft} />
          </View>
        ) : null}

        {/* Quick Stats */}
        <View style={styles.statsRow}>
          <Card style={styles.statCard}>
            <Text style={styles.statLabel}>用餐人数</Text>
            <Stepper
              value={servings}
              onIncrement={() => setServings(Math.min(servings + 1, 20))}
              onDecrement={() => setServings(Math.max(servings - 1, 1))}
            />
          </Card>
          <Card style={styles.statCard}>
            <Text style={styles.statLabel}>预估概览</Text>
            <View style={styles.overviewRow}>
              <View style={styles.overviewItem}>
                <Text style={styles.overviewNum}>{stats.itemCount}</Text>
                <Text style={styles.overviewUnit}>道菜</Text>
              </View>
              <View style={styles.overviewDivider} />
              <View style={styles.overviewItem}>
                <Text style={styles.overviewNum}>{stats.totalTime}</Text>
                <Text style={styles.overviewUnit}>分钟</Text>
              </View>
            </View>
          </Card>
        </View>

        {/* Shopping Shortcut */}
        <TouchableOpacity style={styles.shoppingCard} activeOpacity={0.7}>
          <View style={styles.shoppingIconBg}>
            <Icon name="shopping-bag" size={18} color={colors.primary} />
          </View>
          <View style={styles.shoppingText}>
            <Text style={styles.shoppingTitle}>清单同步</Text>
            <Text style={styles.shoppingDesc}>
              需要买 <Text style={{ color: colors.primary, fontWeight: '600' }}>{shoppingCount}</Text> 样食材
            </Text>
          </View>
          <Icon name="chevron-right" size={18} color={colors.textHint} />
        </TouchableOpacity>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.backgroundWarm },
  scrollContent: { paddingBottom: 120 },
  // Header
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: spacing.xxxl, paddingVertical: spacing.lg },
  headerLeft: { flexDirection: 'row', alignItems: 'center' },
  avatar: {
    width: 40, height: 40, borderRadius: 20, backgroundColor: colors.border,
    alignItems: 'center', justifyContent: 'center', marginRight: 12,
    shadowColor: '#000', shadowOpacity: 0.08, shadowRadius: 6, shadowOffset: { width: 0, height: 2 },
  },
  headerText: { justifyContent: 'center' },
  dateText: { fontSize: 12, color: colors.textHint, marginBottom: 2 },
  greeting: { fontSize: 18, fontWeight: '700', color: colors.textPrimary },
  calendarBtn: {
    width: 38, height: 38, borderRadius: borderRadius.md, backgroundColor: colors.surface,
    alignItems: 'center', justifyContent: 'center',
    shadowColor: '#000', shadowOpacity: 0.06, shadowRadius: 4, shadowOffset: { width: 0, height: 2 },
  },
  // Calendar
  calendarStrip: { marginBottom: spacing.lg },
  dayPill: {
    width: 54, height: 80, alignItems: 'center', justifyContent: 'center',
    marginRight: spacing.sm, borderRadius: borderRadius.lg,
  },
  dayPillActive: {
    backgroundColor: colors.primary,
    shadowColor: colors.primary, shadowOpacity: 0.3, shadowRadius: 8, shadowOffset: { width: 0, height: 4 }, elevation: 4,
  },
  dayLabel: { fontSize: 12, color: colors.textHint, marginBottom: 4 },
  dayLabelActive: { color: 'rgba(255,255,255,0.8)' },
  dayNum: { fontSize: 22, fontWeight: '700', color: colors.textPrimary },
  dayNumActive: { color: '#fff' },
  mealDot: { width: 6, height: 6, borderRadius: 3, backgroundColor: colors.primary, marginTop: 6 },
  // Empty State
  emptySection: {
    marginHorizontal: spacing.xxl, paddingVertical: 32, alignItems: 'center',
    position: 'relative', overflow: 'hidden',
  },
  decorCircleTopRight: {
    position: 'absolute', top: -40, right: -40, width: 128, height: 128, borderRadius: 64,
    backgroundColor: colors.primary, opacity: 0.06,
  },
  decorCircleBottomLeft: {
    position: 'absolute', bottom: -20, left: -40, width: 128, height: 128, borderRadius: 64,
    backgroundColor: colors.primary, opacity: 0.06,
  },
  plateContainer: { position: 'relative', marginBottom: 20 },
  plateCircle: {
    width: 160, height: 160, borderRadius: 80, borderWidth: 2, borderColor: colors.border,
    borderStyle: 'dashed', alignItems: 'center', justifyContent: 'center',
  },
  plateInner: {
    width: 100, height: 100, borderRadius: 50, backgroundColor: colors.borderLight,
    alignItems: 'center', justifyContent: 'center',
  },
  removeBtn: {
    position: 'absolute', bottom: 0, right: 0, width: 36, height: 36, borderRadius: 18,
    backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center',
    shadowColor: colors.primary, shadowOpacity: 0.3, shadowRadius: 6, shadowOffset: { width: 0, height: 2 },
  },
  emptyTitle: { fontSize: 18, fontWeight: '700', color: colors.textPrimary, marginBottom: 8 },
  emptySubtitle: { fontSize: 13, color: colors.textSecondary, textAlign: 'center', marginBottom: 24 },
  ctaRow: { flexDirection: 'row', gap: 20 },
  ctaOutlined: {
    width: 120, height: 80, borderRadius: borderRadius.xl, borderWidth: 1.5, borderColor: colors.border,
    alignItems: 'center', justifyContent: 'center', backgroundColor: colors.surface, gap: 6,
  },
  ctaOutlinedText: { fontSize: 13, fontWeight: '600', color: colors.textPrimary, textAlign: 'center' },
  ctaFilled: {
    width: 128, height: 80, borderRadius: borderRadius.xl,
    backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center', gap: 6,
    shadowColor: colors.primary, shadowOpacity: 0.4, shadowRadius: 16, shadowOffset: { width: 0, height: 6 }, elevation: 6,
  },
  ctaFilledText: { fontSize: 14, fontWeight: '700', color: '#fff' },
  // Stats
  statsRow: { flexDirection: 'row', gap: 16, marginHorizontal: spacing.xxl, marginTop: 20 },
  statCard: { flex: 1, padding: spacing.lg },
  statLabel: { fontSize: 13, color: colors.textHint, marginBottom: 12 },
  overviewRow: { flexDirection: 'row', alignItems: 'center' },
  overviewItem: { alignItems: 'center' },
  overviewNum: { fontSize: 24, fontWeight: '700', color: colors.textPrimary },
  overviewUnit: { fontSize: 12, color: colors.textHint, marginTop: 2 },
  overviewDivider: { width: 1, height: 28, backgroundColor: colors.border, marginHorizontal: 16 },
  // Shopping
  shoppingCard: {
    flexDirection: 'row', alignItems: 'center', marginHorizontal: spacing.xxl, marginTop: 20,
    backgroundColor: colors.surface, borderRadius: borderRadius.lg, padding: spacing.lg,
    shadowColor: '#000', shadowOpacity: 0.04, shadowRadius: 8, shadowOffset: { width: 0, height: 2 }, elevation: 2,
  },
  shoppingIconBg: {
    width: 44, height: 44, borderRadius: 22, backgroundColor: colors.primaryLight + '12',
    alignItems: 'center', justifyContent: 'center', marginRight: 16,
  },
  shoppingText: { flex: 1 },
  shoppingTitle: { fontSize: 16, fontWeight: '600', color: colors.textPrimary, marginBottom: 2 },
  shoppingDesc: { fontSize: 13, color: colors.textSecondary },
});
