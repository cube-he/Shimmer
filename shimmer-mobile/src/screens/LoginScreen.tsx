import React, { useState, useEffect } from 'react';
import {
  View, Text, TextInput, TouchableOpacity, StyleSheet, ScrollView, KeyboardAvoidingView, Platform, Alert,
} from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { colors, spacing, borderRadius, typography } from '../theme';
import { Icon } from '../components/Icon';
import { Button } from '../components/Button';
import { FoodImage } from '../components/FoodImage';
import { authAPI, userAPI } from '../services/api';
import { useAuthStore } from '../services/store';

export default function LoginScreen({ navigation }: any) {
  const [phone, setPhone] = useState('');
  const [code, setCode] = useState('');
  const [codeSent, setCodeSent] = useState(false);
  const [countdown, setCountdown] = useState(0);
  const [loadingSendCode, setLoadingSendCode] = useState(false);
  const [loadingLogin, setLoadingLogin] = useState(false);
  const { setUser } = useAuthStore();

  // Countdown timer effect
  useEffect(() => {
    if (countdown > 0) {
      const timer = setTimeout(() => setCountdown(countdown - 1), 1000);
      return () => clearTimeout(timer);
    }
  }, [countdown]);

  const handleSendCode = async () => {
    if (phone.length !== 11) {
      Alert.alert('错误', '请输入有效的手机号');
      return;
    }

    setLoadingSendCode(true);
    try {
      await authAPI.sendCode(phone);
      setCodeSent(true);
      setCountdown(60);
      Alert.alert('成功', '验证码已发送');
    } catch (error: any) {
      Alert.alert('错误', error.response?.data?.message || '发送验证码失败，请稍后重试');
    } finally {
      setLoadingSendCode(false);
    }
  };

  const handleLogin = async () => {
    if (phone.length !== 11) {
      Alert.alert('错误', '请输入有效的手机号');
      return;
    }

    if (code.length !== 6) {
      Alert.alert('错误', '请输入正确的验证码');
      return;
    }

    setLoadingLogin(true);
    try {
      const res = await authAPI.login(phone, code);
      await AsyncStorage.setItem('access_token', res.data.access_token);
      await AsyncStorage.setItem('refresh_token', res.data.refresh_token);

      const userRes = await userAPI.getMe();
      setUser(userRes.data);
      navigation.replace('MainTabs');
    } catch (error: any) {
      Alert.alert('错误', error.response?.data?.message || '登录失败，请稍后重试');
    } finally {
      setLoadingLogin(false);
    }
  };

  return (
    <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>
      <ScrollView style={styles.container} contentContainerStyle={styles.content} bounces={false}>
        {/* Header */}
        <View style={styles.header}>
          <Text style={styles.brandTitle}>食光</Text>
        </View>

        {/* Hero */}
        <View style={styles.heroContainer}>
          <FoodImage type="chicken" width={326} height={192} borderRadius={12} />
          <View style={styles.heroBadge}>
            <Text style={styles.heroBadgeText}>SHIMMER</Text>
          </View>
        </View>

        {/* Welcome */}
        <View style={styles.welcomeSection}>
          <Text style={styles.welcomeTitle}>欢迎回来！</Text>
          <Text style={styles.welcomeSubtitle}>探索美味，开启你的 AI 烹饪之旅</Text>
        </View>

        {/* Form */}
        <View style={styles.form}>
          <Text style={styles.label}>手机号</Text>
          <View style={styles.inputWrapper}>
            <View style={styles.inputIcon}>
              <Icon name="phone" size={18} color={colors.textHint} />
            </View>
            <TextInput
              style={styles.input}
              placeholder="请输入手机号"
              placeholderTextColor={colors.textHint}
              keyboardType="phone-pad"
              maxLength={11}
              value={phone}
              onChangeText={setPhone}
              editable={!loadingLogin}
            />
          </View>

          <Text style={[styles.label, { marginTop: 20 }]}>验证码</Text>
          <View style={styles.codeRow}>
            <View style={[styles.inputWrapper, { flex: 1 }]}>
              <View style={styles.inputIcon}>
                <Icon name="shield" size={18} color={colors.textHint} />
              </View>
              <TextInput
                style={styles.input}
                placeholder="验证码"
                placeholderTextColor={colors.textHint}
                keyboardType="number-pad"
                maxLength={6}
                value={code}
                onChangeText={setCode}
                editable={!loadingLogin}
              />
            </View>
            <TouchableOpacity
              style={[styles.codeButton, codeSent && styles.codeButtonSent]}
              onPress={handleSendCode}
              disabled={phone.length < 11 || countdown > 0 || loadingSendCode}
              activeOpacity={0.7}
            >
              <Text style={[styles.codeButtonText, phone.length < 11 && { color: colors.textHint }]}>
                {countdown > 0 ? `${countdown}s` : (codeSent ? '已发送' : '获取验证码')}
              </Text>
            </TouchableOpacity>
          </View>

          {/* Login Button */}
          <TouchableOpacity
            style={[styles.loginButton, (loadingLogin || code.length < 6) && { opacity: 0.6 }]}
            onPress={handleLogin}
            activeOpacity={0.8}
            disabled={loadingLogin || code.length < 6}
          >
            {loadingLogin ? (
              <View style={{ marginRight: 8 }}>
                <Icon name="loading" size={18} color="#fff" />
              </View>
            ) : (
              <View style={{ marginLeft: 8 }}>
                <Icon name="chopsticks" size={18} color="#fff" />
              </View>
            )}
            <Text style={styles.loginButtonText}>{loadingLogin ? '登录中...' : '登录'}</Text>
          </TouchableOpacity>
        </View>

        {/* Social Login */}
        <View style={styles.socialSection}>
          <View style={styles.dividerRow}>
            <View style={styles.dividerLine} />
            <Text style={styles.dividerText}>或者使用社交账号登录</Text>
            <View style={styles.dividerLine} />
          </View>

          <View style={styles.socialButtons}>
            {[
              { name: 'wechat', label: 'WECHAT', color: colors.wechat },
              { name: 'mail', label: 'WEIBO', color: colors.weibo },
              { name: 'mail', label: 'EMAIL', color: colors.email },
            ].map((item) => (
              <TouchableOpacity key={item.label} style={styles.socialButton}>
                <View style={[styles.socialIcon, { backgroundColor: item.color + '15' }]}>
                  <Icon name={item.name} size={22} color={item.color} />
                </View>
                <Text style={styles.socialLabel}>{item.label}</Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>

        {/* Footer */}
        <View style={styles.footer}>
          <Text style={styles.footerText}>
            还没有账号？<Text style={styles.footerLink}>立即注册</Text>
          </Text>
          <Text style={styles.legalText}>服务协议 · 隐私政策</Text>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.backgroundWarm },
  content: { paddingBottom: 40 },
  header: { alignItems: 'center', paddingTop: 60, marginBottom: 16 },
  brandTitle: { fontSize: 24, fontWeight: '700', color: colors.primary },
  heroContainer: { alignSelf: 'center', marginBottom: 24, position: 'relative' },
  heroBadge: {
    position: 'absolute', bottom: 12, left: 12,
    backgroundColor: '#fff', paddingHorizontal: 12, paddingVertical: 6,
    borderRadius: 12, shadowColor: '#000', shadowOpacity: 0.1, shadowRadius: 8, shadowOffset: { width: 0, height: 2 }, elevation: 3,
  },
  heroBadgeText: { fontSize: 12, fontWeight: '600', color: colors.primary },
  welcomeSection: { alignItems: 'center', marginBottom: 8, paddingHorizontal: 32 },
  welcomeTitle: { fontSize: 32, fontWeight: '700', color: colors.textPrimary, marginBottom: 8 },
  welcomeSubtitle: { fontSize: 14, color: colors.textSecondary },
  form: { paddingHorizontal: 32, marginTop: 24 },
  label: { fontSize: 14, fontWeight: '500', color: colors.textPrimary, marginBottom: 8 },
  inputWrapper: {
    flexDirection: 'row', alignItems: 'center',
    backgroundColor: '#fff', borderRadius: borderRadius.md, borderWidth: 1, borderColor: colors.border,
    height: 56,
  },
  inputIcon: { width: 44, alignItems: 'center', justifyContent: 'center' },
  input: { flex: 1, fontSize: 14, color: colors.textPrimary, paddingRight: 16 },
  codeRow: { flexDirection: 'row', gap: 8 },
  codeButton: {
    height: 56, paddingHorizontal: 14,
    backgroundColor: '#fff', borderRadius: borderRadius.md, borderWidth: 1, borderColor: colors.border,
    alignItems: 'center', justifyContent: 'center',
  },
  codeButtonSent: { borderColor: colors.success },
  codeButtonText: { fontSize: 13, color: colors.textSecondary, fontWeight: '500' },
  loginButton: {
    height: 56, borderRadius: borderRadius.lg,
    backgroundColor: colors.primary, flexDirection: 'row',
    alignItems: 'center', justifyContent: 'center', marginTop: 28,
    shadowColor: colors.primary, shadowOpacity: 0.35, shadowRadius: 12, shadowOffset: { width: 0, height: 6 }, elevation: 6,
  },
  loginButtonText: { fontSize: 18, fontWeight: '700', color: '#fff' },
  socialSection: { paddingHorizontal: 32, marginTop: 32 },
  dividerRow: { flexDirection: 'row', alignItems: 'center', marginBottom: 24 },
  dividerLine: { flex: 1, height: 1, backgroundColor: colors.border },
  dividerText: { marginHorizontal: 12, fontSize: 12, color: colors.textHint },
  socialButtons: { flexDirection: 'row', justifyContent: 'center', gap: 36 },
  socialButton: { alignItems: 'center' },
  socialIcon: {
    width: 52, height: 52, borderRadius: 26, alignItems: 'center', justifyContent: 'center', marginBottom: 8,
  },
  socialLabel: { fontSize: 11, color: colors.textSecondary, fontWeight: '500' },
  footer: { alignItems: 'center', marginTop: 32, paddingHorizontal: 32 },
  footerText: { fontSize: 14, color: colors.textSecondary },
  footerLink: { color: colors.primary, fontWeight: '600' },
  legalText: { fontSize: 12, color: colors.textHint, marginTop: 12 },
});
