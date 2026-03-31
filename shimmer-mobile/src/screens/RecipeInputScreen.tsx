import React, { useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, TextInput, ActivityIndicator, Alert } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { colors, spacing, borderRadius } from '../theme';
import { Icon, Button } from '../components';
import { aiAPI } from '../services/api';
import * as ImagePicker from 'expo-image-picker';

export default function RecipeInputScreen({ navigation }: any) {
  const insets = useSafeAreaInsets();
  const [inputMethod, setInputMethod] = useState<'url' | 'photo' | 'text'>('url');
  const [urlText, setUrlText] = useState('');
  const [manualText, setManualText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [selectedImage, setSelectedImage] = useState<string | null>(null);

  const handleParse = async () => {
    if (isLoading) return;

    try {
      setIsLoading(true);

      let parseData: any = {};

      if (inputMethod === 'url') {
        if (!urlText.trim()) {
          Alert.alert('提示', '请输入食谱链接');
          setIsLoading(false);
          return;
        }
        parseData = { type: 'url', content: urlText };
      } else if (inputMethod === 'text') {
        if (!manualText.trim()) {
          Alert.alert('提示', '请输入食谱内容');
          setIsLoading(false);
          return;
        }
        parseData = { type: 'text', content: manualText };
      } else if (inputMethod === 'photo') {
        if (!selectedImage) {
          Alert.alert('提示', '请先选择图片');
          setIsLoading(false);
          return;
        }
        parseData = { type: 'photo', content: selectedImage };
      }

      const res = await aiAPI.parseRecipe(parseData);

      if (res.data && res.data.recipe) {
        navigation.navigate('RecipeDetail', {
          recipeId: res.data.recipe.id,
          recipe: res.data.recipe
        });
      } else {
        Alert.alert('错误', '解析失败，请重试');
      }
    } catch (error) {
      console.error('Failed to parse recipe:', error);
      Alert.alert('错误', '解析失败，请检查输入内容后重试');
    } finally {
      setIsLoading(false);
    }
  };

  const handlePickImage = async () => {
    try {
      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        allowsEditing: false,
        aspect: [4, 3],
        quality: 0.8,
      });

      if (!result.canceled && result.assets && result.assets[0]) {
        setSelectedImage(result.assets[0].uri);
      }
    } catch (error) {
      console.error('Failed to pick image:', error);
      Alert.alert('错误', '选择图片失败');
    }
  };

  const handleTakePhoto = async () => {
    try {
      const result = await ImagePicker.launchCameraAsync({
        allowsEditing: false,
        aspect: [4, 3],
        quality: 0.8,
      });

      if (!result.canceled && result.assets && result.assets[0]) {
        setSelectedImage(result.assets[0].uri);
      }
    } catch (error) {
      console.error('Failed to take photo:', error);
      Alert.alert('错误', '拍照失败');
    }
  };

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => navigation.goBack()} style={styles.backBtn}>
          <Icon name="chevron-left" size={24} color={colors.textPrimary} />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>智能食谱输入</Text>
        <View style={{ width: 40 }} />
      </View>

      <ScrollView contentContainerStyle={styles.scrollContent}>
        <Text style={styles.sectionTitle}>选择输入方式</Text>
        <View style={styles.methodRow}>
          {[
            { key: 'url', icon: 'link', label: '粘贴链接' },
            { key: 'photo', icon: 'camera', label: '拍照识别' },
            { key: 'text', icon: 'edit', label: '手动输入' },
          ].map((m) => (
            <TouchableOpacity
              key={m.key}
              style={[styles.methodCard, inputMethod === m.key && styles.methodCardActive]}
              onPress={() => setInputMethod(m.key as any)}
            >
              <Icon name={m.icon} size={24} color={inputMethod === m.key ? colors.primary : colors.textHint} />
              <Text style={[styles.methodLabel, inputMethod === m.key && { color: colors.primary }]}>{m.label}</Text>
            </TouchableOpacity>
          ))}
        </View>

        {inputMethod === 'url' && (
          <View style={styles.inputSection}>
            <Text style={styles.inputLabel}>食谱链接</Text>
            <TextInput
              style={styles.urlInput}
              placeholder="粘贴食谱链接..."
              placeholderTextColor={colors.textHint}
              value={urlText}
              onChangeText={setUrlText}
              editable={!isLoading}
            />
          </View>
        )}
        {inputMethod === 'photo' && (
          <View style={styles.photoContainer}>
            {selectedImage ? (
              <View style={styles.photoPreview}>
                <Text style={styles.photoPreviewText}>已选择图片</Text>
                <TouchableOpacity
                  style={styles.changePhotoBtn}
                  onPress={handlePickImage}
                  disabled={isLoading}
                >
                  <Text style={styles.changePhotoBtnText}>更换图片</Text>
                </TouchableOpacity>
              </View>
            ) : (
              <View style={styles.photoButtonsRow}>
                <TouchableOpacity
                  style={styles.photoOptionBtn}
                  onPress={handleTakePhoto}
                  disabled={isLoading}
                >
                  <Icon name="camera" size={32} color={colors.primary} />
                  <Text style={styles.photoOptionText}>拍照</Text>
                </TouchableOpacity>
                <TouchableOpacity
                  style={styles.photoOptionBtn}
                  onPress={handlePickImage}
                  disabled={isLoading}
                >
                  <Icon name="image" size={32} color={colors.primary} />
                  <Text style={styles.photoOptionText}>相册</Text>
                </TouchableOpacity>
              </View>
            )}
          </View>
        )}
        {inputMethod === 'text' && (
          <View style={styles.inputSection}>
            <Text style={styles.inputLabel}>食谱内容</Text>
            <TextInput
              style={styles.textArea}
              placeholder="在这里输入食谱内容..."
              placeholderTextColor={colors.textHint}
              multiline
              value={manualText}
              onChangeText={setManualText}
              textAlignVertical="top"
              editable={!isLoading}
            />
          </View>
        )}

        {isLoading ? (
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color={colors.primary} />
            <Text style={styles.loadingText}>AI 正在解析食谱...</Text>
          </View>
        ) : (
          <TouchableOpacity
            style={styles.parseButton}
            onPress={handleParse}
            activeOpacity={0.8}
          >
            <Icon name="sparkle" size={18} color="#fff" />
            <Text style={styles.parseButtonText}>开始解析</Text>
          </TouchableOpacity>
        )}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.backgroundWarm },
  header: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: spacing.lg, height: 56 },
  backBtn: { width: 40, height: 40, alignItems: 'center', justifyContent: 'center' },
  headerTitle: { fontSize: 17, fontWeight: '600', color: colors.textPrimary },
  scrollContent: { paddingHorizontal: spacing.xxl, paddingBottom: 40 },
  sectionTitle: { fontSize: 18, fontWeight: '700', color: colors.textPrimary, marginTop: 16, marginBottom: 16 },
  methodRow: { flexDirection: 'row', gap: 12, marginBottom: 24 },
  methodCard: {
    flex: 1, alignItems: 'center', justifyContent: 'center', paddingVertical: 20,
    backgroundColor: colors.surface, borderRadius: borderRadius.lg, borderWidth: 1.5, borderColor: colors.borderLight, gap: 8,
  },
  methodCardActive: { borderColor: colors.primary, backgroundColor: colors.primary + '08' },
  methodLabel: { fontSize: 13, fontWeight: '500', color: colors.textSecondary },
  inputSection: { marginTop: 8 },
  inputLabel: { fontSize: 14, fontWeight: '500', color: colors.textPrimary, marginBottom: 10 },
  urlInput: { height: 52, backgroundColor: colors.surface, borderRadius: borderRadius.md, paddingHorizontal: 16, fontSize: 14, color: colors.textPrimary, borderWidth: 1, borderColor: colors.borderLight },
  photoContainer: { marginTop: 8, marginBottom: 24 },
  photoPreview: {
    height: 200, backgroundColor: colors.surface, borderRadius: borderRadius.lg,
    borderWidth: 2, borderColor: colors.primary, borderStyle: 'solid',
    alignItems: 'center', justifyContent: 'center', gap: 12,
  },
  photoPreviewText: { fontSize: 15, fontWeight: '600', color: colors.primary },
  changePhotoBtn: {
    paddingHorizontal: 20, paddingVertical: 10,
    backgroundColor: colors.primary, borderRadius: borderRadius.md,
  },
  changePhotoBtnText: { fontSize: 14, fontWeight: '600', color: '#fff' },
  photoButtonsRow: {
    flexDirection: 'row', gap: 12,
  },
  photoOptionBtn: {
    flex: 1, height: 140, backgroundColor: colors.surface, borderRadius: borderRadius.lg,
    borderWidth: 2, borderColor: colors.borderLight, borderStyle: 'dashed',
    alignItems: 'center', justifyContent: 'center', gap: 8,
  },
  photoOptionText: { fontSize: 13, fontWeight: '500', color: colors.textSecondary },
  textArea: {
    height: 200, backgroundColor: colors.surface, borderRadius: borderRadius.md,
    paddingHorizontal: 16, paddingTop: 16, fontSize: 14, color: colors.textPrimary,
    borderWidth: 1, borderColor: colors.borderLight,
  },
  parseButton: {
    height: 56, backgroundColor: colors.primary, borderRadius: borderRadius.lg,
    flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 10,
    marginTop: 32,
    shadowColor: colors.primary, shadowOpacity: 0.3, shadowRadius: 8, shadowOffset: { width: 0, height: 4 }, elevation: 4,
  },
  parseButtonText: { fontSize: 16, fontWeight: '600', color: '#fff' },
  loadingContainer: { alignItems: 'center', justifyContent: 'center', marginTop: 60, gap: 16 },
  loadingText: { fontSize: 15, color: colors.textSecondary },
});
