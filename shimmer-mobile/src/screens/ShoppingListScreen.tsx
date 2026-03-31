import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, ActivityIndicator } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { colors, spacing, borderRadius } from '../theme';
import { Icon } from '../components';
import { shoppingListAPI } from '../services/api';
import { useShoppingListStore } from '../services/store';

// Fallback data when API returns empty or fails
const fallbackGroups = [
  { category: '蔬菜类', items: [
    { id: 1, name: '西兰花', quantity: 200, unit: 'g', is_purchased: false },
    { id: 2, name: '彩椒', quantity: 1, unit: '个', is_purchased: false },
    { id: 3, name: '樱桃番茄', quantity: 10, unit: '颗', is_purchased: false },
  ]},
  { category: '肉类', items: [
    { id: 4, name: '鸡胸肉', quantity: 300, unit: 'g', is_purchased: false },
    { id: 5, name: '三文鱼', quantity: 300, unit: 'g', is_purchased: false },
  ]},
  { category: '调料类', items: [
    { id: 6, name: '橄榄油', quantity: 1, unit: '瓶', is_purchased: false },
    { id: 7, name: '黑胡椒', quantity: 1, unit: '瓶', is_purchased: false },
    { id: 8, name: '柠檬', quantity: 2, unit: '个', is_purchased: false },
  ]},
];

export default function ShoppingListScreen() {
  const insets = useSafeAreaInsets();
  const { activeList, setActiveList, toggleItem } = useShoppingListStore();
  const [isLoading, setIsLoading] = useState(true);
  const [groups, setGroups] = useState(fallbackGroups);

  useEffect(() => {
    fetchList();
  }, []);

  const fetchList = async () => {
    try {
      setIsLoading(true);
      const res = await shoppingListAPI.getActive();
      setActiveList(res.data);
      // Group items by category from API response
      if (res.data?.items?.length) {
        const grouped = groupByCategory(res.data.items);
        setGroups(grouped);
      } else {
        setGroups(fallbackGroups);
      }
    } catch {
      // Use fallback on error
      setGroups(fallbackGroups);
    } finally {
      setIsLoading(false);
    }
  };

  const groupByCategory = (items: any[]) => {
    const map: Record<string, any[]> = {};
    items.forEach(item => {
      const cat = item.category || '其他';
      if (!map[cat]) map[cat] = [];
      map[cat].push(item);
    });
    return Object.entries(map).map(([category, items]) => ({ category, items }));
  };

  const handleToggle = async (itemId: number) => {
    toggleItem(itemId);
    try {
      const item = groups.flatMap(g => g.items).find(i => i.id === itemId);
      if (item) {
        await shoppingListAPI.updateItem(itemId, { is_purchased: !item.is_purchased });
      }
    } catch {
      // Revert on error
      toggleItem(itemId);
    }
  };

  const totalItems = groups.reduce((s, g) => s + g.items.length, 0);
  const completedItems = groups.reduce((s, g) => s + g.items.filter((i: any) => i.is_purchased).length, 0);

  if (isLoading) {
    return (
      <View style={[styles.container, { paddingTop: insets.top }]}>
        <View style={styles.header}>
          <Text style={styles.headerTitle}>购物清单</Text>
        </View>
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color={colors.primary} />
        </View>
      </View>
    );
  }

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>购物清单</Text>
        <Text style={styles.headerCount}>{completedItems}/{totalItems} 已购买</Text>
      </View>

      <ScrollView contentContainerStyle={styles.scrollContent} showsVerticalScrollIndicator={false}>
        {groups.map((group) => (
          <View key={group.category} style={styles.group}>
            <Text style={styles.groupTitle}>{group.category}</Text>
            {group.items.map((item) => (
              <TouchableOpacity key={item.id} style={styles.itemRow} onPress={() => handleToggle(item.id)} activeOpacity={0.7}>
                <View style={[styles.checkbox, item.is_purchased && styles.checkboxChecked]}>
                  {item.is_purchased && <Icon name="check" size={14} color="#fff" />}
                </View>
                <Text style={[styles.itemName, item.is_purchased && styles.itemChecked]}>{item.name}</Text>
                <Text style={[styles.itemAmount, item.is_purchased && styles.itemChecked]}>
                  {item.quantity}{item.unit}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        ))}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.backgroundWarm },
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: spacing.xxl, paddingVertical: spacing.lg },
  headerTitle: { fontSize: 24, fontWeight: '700', color: colors.textPrimary },
  headerCount: { fontSize: 14, color: colors.textHint },
  loadingContainer: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  scrollContent: { paddingHorizontal: spacing.xxl, paddingBottom: 120 },
  group: { marginBottom: 24 },
  groupTitle: { fontSize: 13, fontWeight: '600', color: colors.textHint, letterSpacing: 1, marginBottom: 12, textTransform: 'uppercase' },
  itemRow: {
    flexDirection: 'row', alignItems: 'center', paddingVertical: 14, paddingHorizontal: 16,
    backgroundColor: colors.surface, borderRadius: borderRadius.md, marginBottom: 8,
  },
  checkbox: {
    width: 22, height: 22, borderRadius: 6, borderWidth: 2, borderColor: colors.border,
    alignItems: 'center', justifyContent: 'center', marginRight: 14,
  },
  checkboxChecked: { backgroundColor: colors.success, borderColor: colors.success },
  itemName: { flex: 1, fontSize: 15, color: colors.textPrimary },
  itemAmount: { fontSize: 14, color: colors.textSecondary },
  itemChecked: { textDecorationLine: 'line-through', color: colors.textHint },
});
