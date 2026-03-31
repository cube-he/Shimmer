import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  View, Text, StyleSheet, TouchableOpacity, Animated, Vibration, Alert,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { colors, spacing, borderRadius } from '../theme';
import { Icon } from '../components';
import { cookingAPI } from '../services/api';
import { CookingState } from '../types';

export default function CookingModeScreen({ navigation, route }: any) {
  const insets = useSafeAreaInsets();
  const { recipeId } = route.params;
  const ws = useRef<WebSocket | null>(null);

  const [state, setState] = useState<CookingState | null>(null);
  const [connected, setConnected] = useState(false);
  const [recipeTitle, setRecipeTitle] = useState('');
  const progressAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    loadRecipeInfo();
    connectWs();
    return () => {
      ws.current?.close();
    };
  }, []);

  useEffect(() => {
    if (state) {
      Animated.timing(progressAnim, {
        toValue: state.progress,
        duration: 300,
        useNativeDriver: false,
      }).start();
    }
  }, [state?.progress]);

  const loadRecipeInfo = async () => {
    try {
      const res = await cookingAPI.getSteps(recipeId);
      setRecipeTitle(res.data.recipe_title);
    } catch {}
  };

  const connectWs = () => {
    const url = cookingAPI.getWsUrl(recipeId);
    const socket = new WebSocket(url);
    ws.current = socket;

    socket.onopen = () => {
      setConnected(true);
      send({ action: 'start' });
    };

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'state') {
        setState(data as CookingState);
      } else if (data.type === 'timer') {
        setState(prev => prev ? { ...prev, timer_remaining: data.remaining } : prev);
      } else if (data.type === 'timer_done') {
        Vibration.vibrate([0, 500, 200, 500]);
      } else if (data.type === 'complete') {
        Alert.alert('烹饪完成！', data.message, [
          { text: '好的', onPress: () => navigation.goBack() }
        ]);
      }
    };

    socket.onclose = () => setConnected(false);
    socket.onerror = () => setConnected(false);
  };

  const send = (msg: any) => {
    if (ws.current?.readyState === WebSocket.OPEN) {
      ws.current.send(JSON.stringify(msg));
    }
  };

  const formatTime = (seconds: number) => {
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  };

  if (!state) {
    return (
      <View style={[styles.container, styles.center]}>
        <Text style={styles.loadingText}>正在连接烹饪模式...</Text>
      </View>
    );
  }

  const currentStep = state.step;

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity onPress={() => {
          Alert.alert('退出烹饪', '确定退出烹饪模式吗？', [
            { text: '取消' },
            { text: '退出', style: 'destructive', onPress: () => {
              send({ action: 'finish' });
              navigation.goBack();
            }}
          ]);
        }}>
          <Icon name="chevron-left" size={24} color="#fff" />
        </TouchableOpacity>
        <Text style={styles.headerTitle} numberOfLines={1}>{recipeTitle}</Text>
        <Text style={styles.stepCount}>
          {state.current_step + 1}/{state.total_steps}
        </Text>
      </View>

      {/* Progress bar */}
      <View style={styles.progressBar}>
        <Animated.View style={[styles.progressFill, {
          width: progressAnim.interpolate({
            inputRange: [0, 1],
            outputRange: ['0%', '100%'],
          })
        }]} />
      </View>

      {/* Step Content */}
      <View style={styles.stepArea}>
        <View style={styles.stepBadge}>
          <Text style={styles.stepBadgeText}>步骤 {state.current_step + 1}</Text>
        </View>
        <Text style={styles.instruction}>{currentStep?.instruction}</Text>
        {currentStep?.tip ? (
          <View style={styles.tipBox}>
            <Icon name="sparkle" size={14} color={colors.warning} />
            <Text style={styles.tipText}>{currentStep.tip}</Text>
          </View>
        ) : null}
      </View>

      {/* Timer */}
      {currentStep && currentStep.duration > 0 && (
        <View style={styles.timerArea}>
          <Text style={styles.timerDisplay}>{formatTime(state.timer_remaining)}</Text>
          <View style={styles.timerControls}>
            {!state.timer_running ? (
              <TouchableOpacity style={styles.timerBtn} onPress={() => send({ action: 'start_timer' })}>
                <Icon name="clock" size={20} color="#fff" />
                <Text style={styles.timerBtnText}>开始计时</Text>
              </TouchableOpacity>
            ) : state.is_paused ? (
              <TouchableOpacity style={styles.timerBtn} onPress={() => send({ action: 'resume_timer' })}>
                <Text style={styles.timerBtnText}>继续</Text>
              </TouchableOpacity>
            ) : (
              <TouchableOpacity style={[styles.timerBtn, { backgroundColor: colors.warning }]} onPress={() => send({ action: 'pause_timer' })}>
                <Text style={styles.timerBtnText}>暂停</Text>
              </TouchableOpacity>
            )}
            <TouchableOpacity style={[styles.timerBtn, { backgroundColor: 'rgba(255,255,255,0.2)' }]} onPress={() => send({ action: 'reset_timer' })}>
              <Text style={styles.timerBtnText}>重置</Text>
            </TouchableOpacity>
          </View>
        </View>
      )}

      {/* Navigation */}
      <View style={[styles.navRow, { paddingBottom: insets.bottom + 16 }]}>
        <TouchableOpacity
          style={[styles.navBtn, state.current_step === 0 && styles.navBtnDisabled]}
          disabled={state.current_step === 0}
          onPress={() => send({ action: 'prev_step' })}
        >
          <Icon name="chevron-left" size={20} color={state.current_step === 0 ? '#666' : '#fff'} />
          <Text style={[styles.navBtnText, state.current_step === 0 && { color: '#666' }]}>上一步</Text>
        </TouchableOpacity>

        <TouchableOpacity style={styles.completeBtn} onPress={() => send({ action: 'complete_step' })}>
          <Icon name="check" size={22} color="#fff" />
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.navBtn, state.current_step >= state.total_steps - 1 && styles.navBtnDisabled]}
          disabled={state.current_step >= state.total_steps - 1}
          onPress={() => send({ action: 'next_step' })}
        >
          <Text style={[styles.navBtnText, state.current_step >= state.total_steps - 1 && { color: '#666' }]}>下一步</Text>
          <Icon name="chevron-right" size={20} color={state.current_step >= state.total_steps - 1 ? '#666' : '#fff'} />
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#1A1A2E' },
  center: { justifyContent: 'center', alignItems: 'center' },
  loadingText: { color: '#fff', fontSize: 16 },
  header: {
    flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between',
    paddingHorizontal: 20, paddingVertical: 16,
  },
  headerTitle: { flex: 1, fontSize: 17, fontWeight: '600', color: '#fff', textAlign: 'center', marginHorizontal: 16 },
  stepCount: { fontSize: 14, color: 'rgba(255,255,255,0.6)' },
  progressBar: { height: 4, backgroundColor: 'rgba(255,255,255,0.1)', marginHorizontal: 20 },
  progressFill: { height: '100%', backgroundColor: colors.primary, borderRadius: 2 },
  stepArea: { flex: 1, paddingHorizontal: 28, paddingTop: 40, justifyContent: 'center' },
  stepBadge: {
    alignSelf: 'flex-start', backgroundColor: colors.primary, paddingHorizontal: 16,
    paddingVertical: 6, borderRadius: 16, marginBottom: 20,
  },
  stepBadgeText: { color: '#fff', fontSize: 13, fontWeight: '600' },
  instruction: { fontSize: 22, fontWeight: '600', color: '#fff', lineHeight: 34 },
  tipBox: {
    flexDirection: 'row', alignItems: 'flex-start', gap: 8, marginTop: 24,
    backgroundColor: 'rgba(255,193,7,0.1)', padding: 16, borderRadius: 12,
  },
  tipText: { flex: 1, color: 'rgba(255,255,255,0.7)', fontSize: 14, lineHeight: 22 },
  timerArea: { alignItems: 'center', paddingVertical: 24 },
  timerDisplay: { fontSize: 56, fontWeight: '700', color: '#fff', fontVariant: ['tabular-nums'] },
  timerControls: { flexDirection: 'row', gap: 16, marginTop: 16 },
  timerBtn: {
    paddingHorizontal: 24, paddingVertical: 12, borderRadius: 24,
    backgroundColor: colors.primary, flexDirection: 'row', alignItems: 'center', gap: 8,
  },
  timerBtnText: { color: '#fff', fontSize: 15, fontWeight: '600' },
  navRow: {
    flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between',
    paddingHorizontal: 20, paddingTop: 16,
  },
  navBtn: { flexDirection: 'row', alignItems: 'center', gap: 6, paddingVertical: 12, paddingHorizontal: 16 },
  navBtnDisabled: { opacity: 0.4 },
  navBtnText: { color: '#fff', fontSize: 15, fontWeight: '500' },
  completeBtn: {
    width: 60, height: 60, borderRadius: 30, backgroundColor: colors.success,
    alignItems: 'center', justifyContent: 'center',
    shadowColor: colors.success, shadowOpacity: 0.4, shadowRadius: 12, shadowOffset: { width: 0, height: 4 },
  },
});
