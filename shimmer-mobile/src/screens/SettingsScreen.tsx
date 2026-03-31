import React from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Alert, Image } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { colors, spacing, borderRadius } from '../theme';
import { Icon } from '../components';
import { useAuthStore } from '../services/store';
import { userAPI } from '../services/api';
import AsyncStorage from '@react-native-async-storage/async-storage';

const settingGroups = [
  {
    title: '个人',
    items: [
      { icon: 'user', label: '个人信息', hasArrow: true },
      { icon: 'heart', label: '口味偏好', hasArrow: true },
      { icon: 'info', label: '过敏原设置', hasArrow: true },
    ],
  },
  {
    title: '通用',
    items: [
      { icon: 'bell', label: '通知设置', hasArrow: true },
      { icon: 'link', label: '数据同步', hasArrow: true },
    ],
  },
  {
    title: '关于',
    items: [
      { icon: 'info', label: '关于食光', hasArrow: true },
      { icon: 'edit', label: '帮助与反馈', hasArrow: true },
      { icon: 'shield', label: '用户协议', hasArrow: true },
    ],
  },
];

export default function SettingsScreen({ navigation }: any) {
  const insets = useSafeAreaInsets();
  const { user, logout } = useAuthStore();

  const handleLogout = () => {
    Alert.alert('退出登录', '确定要退出吗？', [
      { text: '取消' },
      {
        text: '确定',
        style: 'destructive',
        onPress: async () => {
          try {
            logout();
            await AsyncStorage.removeItem('auth_token');
            navigation.reset({ index: 0, routes: [{ name: 'Login' }] });
          } catch (error) {
            console.error('Logout error:', error);
          }
        }
      },
    ]);
  };

  const handleProfileEdit = () => {
    // Navigate to profile edit screen when available
    // For now, just a placeholder
    console.log('Navigate to profile edit screen');
  };

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      <ScrollView contentContainerStyle={styles.scrollContent} showsVerticalScrollIndicator={false}>
        {/* Profile Card */}
        <View style={styles.profileCard}>
          <View style={styles.profileAvatar}>
            {user?.avatar_url ? (
              <Image
                source={{ uri: user.avatar_url }}
                style={styles.avatarImage}
              />
            ) : (
              <Icon name="user" size={28} color={colors.textHint} />
            )}
          </View>
          <View style={styles.profileInfo}>
            <Text style={styles.profileName}>{user?.nickname || '食光体验官'}</Text>
            <Text style={styles.profileBio}>热爱烹饪，探索美食的乐趣</Text>
          </View>
          <TouchableOpacity style={styles.editBtn} onPress={handleProfileEdit}>
            <Icon name="edit" size={16} color={colors.primary} />
          </TouchableOpacity>
        </View>

        {/* Setting Groups */}
        {settingGroups.map((group) => (
          <View key={group.title} style={styles.group}>
            <Text style={styles.groupTitle}>{group.title}</Text>
            <View style={styles.groupCard}>
              {group.items.map((item, i) => (
                <TouchableOpacity key={item.label} style={[styles.settingRow, i < group.items.length - 1 && styles.settingRowBorder]} activeOpacity={0.6}>
                  <View style={styles.settingIconBg}>
                    <Icon name={item.icon} size={18} color={colors.primary} />
                  </View>
                  <Text style={styles.settingLabel}>{item.label}</Text>
                  {item.hasArrow && <Icon name="chevron-right" size={18} color={colors.textHint} />}
                </TouchableOpacity>
              ))}
            </View>
          </View>
        ))}

        {/* Logout */}
        <TouchableOpacity
          style={styles.logoutButton}
          onPress={handleLogout}
        >
          <Icon name="log-out" size={18} color={colors.error} />
          <Text style={styles.logoutText}>退出登录</Text>
        </TouchableOpacity>

        <Text style={styles.versionText}>食光 (Shimmer) v1.0.0</Text>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.backgroundWarm },
  scrollContent: { paddingHorizontal: spacing.xxl, paddingBottom: 120 },
  profileCard: {
    flexDirection: 'row', alignItems: 'center', padding: spacing.xl,
    backgroundColor: colors.surface, borderRadius: borderRadius.lg, marginTop: 16,
    shadowColor: '#000', shadowOpacity: 0.04, shadowRadius: 8, shadowOffset: { width: 0, height: 2 }, elevation: 2,
  },
  profileAvatar: {
    width: 56, height: 56, borderRadius: 28, backgroundColor: colors.borderLight,
    alignItems: 'center', justifyContent: 'center', marginRight: 16, overflow: 'hidden',
  },
  avatarImage: { width: 56, height: 56 },
  profileInfo: { flex: 1 },
  profileName: { fontSize: 18, fontWeight: '700', color: colors.textPrimary, marginBottom: 4 },
  profileBio: { fontSize: 13, color: colors.textSecondary },
  editBtn: { width: 36, height: 36, borderRadius: 18, backgroundColor: colors.primary + '10', alignItems: 'center', justifyContent: 'center' },
  group: { marginTop: 24 },
  groupTitle: { fontSize: 13, fontWeight: '600', color: colors.textHint, marginBottom: 10, marginLeft: 4 },
  groupCard: { backgroundColor: colors.surface, borderRadius: borderRadius.lg, overflow: 'hidden' },
  settingRow: { flexDirection: 'row', alignItems: 'center', paddingVertical: 16, paddingHorizontal: 16 },
  settingRowBorder: { borderBottomWidth: 1, borderBottomColor: colors.borderLight },
  settingIconBg: { width: 36, height: 36, borderRadius: 10, backgroundColor: colors.primary + '10', alignItems: 'center', justifyContent: 'center', marginRight: 14 },
  settingLabel: { flex: 1, fontSize: 15, color: colors.textPrimary },
  logoutButton: {
    flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 8,
    height: 52, backgroundColor: colors.errorLight, borderRadius: borderRadius.lg, marginTop: 32,
  },
  logoutText: { fontSize: 16, fontWeight: '600', color: colors.error },
  versionText: { textAlign: 'center', fontSize: 12, color: colors.textHint, marginTop: 24 },
});
