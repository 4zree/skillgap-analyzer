import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS } from '../constants/theme';
import { getApiBase } from '../services/api';

export default function Header({ onOpenHostModal }) {
  const currentUrl = getApiBase();
  // Display only hostname and port
  const hostDisplay = currentUrl.replace(/^https?:\/\//, '').replace(/\/api$/, '');

  return (
    <View style={styles.headerContainer}>
      <View style={styles.brandRow}>
        {/* Custom Logo Icon */}
        <View style={styles.logoBadge}>
          <Ionicons name="sparkles" size={16} color="#ffffff" />
        </View>

        <View style={styles.titleColumn}>
          <View style={styles.titleRow}>
            <Text style={styles.brandNameBold}>SkillGap</Text>
            <Text style={styles.brandNameSub}>Analyzer</Text>
            <View style={styles.editionPill}>
              <Text style={styles.editionText}>SDK 58</Text>
            </View>
          </View>
          <Text style={styles.subtitle}>Sistem Analisis Kesenjangan Keterampilan</Text>
        </View>

        {/* Server IP Pill */}
        <TouchableOpacity style={styles.hostPill} onPress={onOpenHostModal}>
          <View style={styles.onlineDot} />
          <Text style={styles.hostText} numberOfLines={1}>{hostDisplay}</Text>
          <Ionicons name="settings-sharp" size={11} color={COLORS.textSub} style={{ marginLeft: 3 }} />
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  headerContainer: {
    backgroundColor: '#ffffff',
    paddingHorizontal: 16,
    paddingTop: 10,
    paddingBottom: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  brandRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  logoBadge: {
    width: 36,
    height: 36,
    borderRadius: 10,
    backgroundColor: COLORS.primary,
    alignItems: 'center',
    justifyContent: 'center',
    shadowColor: COLORS.primary,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.3,
    shadowRadius: 4,
    elevation: 3,
    marginRight: 10,
  },
  titleColumn: {
    flex: 1,
  },
  titleRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  brandNameBold: {
    fontSize: 17,
    fontWeight: '900',
    color: '#1e1b4b',
    letterSpacing: -0.3,
  },
  brandNameSub: {
    fontSize: 17,
    fontWeight: '400',
    color: COLORS.primary,
    marginLeft: 3,
    letterSpacing: -0.3,
  },
  editionPill: {
    backgroundColor: '#f5f3ff',
    paddingHorizontal: 5,
    paddingVertical: 1,
    borderRadius: 4,
    borderWidth: 1,
    borderColor: '#ddd6fe',
    marginLeft: 6,
  },
  editionText: {
    fontSize: 9,
    fontWeight: '800',
    color: '#6d28d9',
  },
  subtitle: {
    fontSize: 10,
    color: COLORS.textSub,
    marginTop: 1,
  },
  hostPill: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f8fafc',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#e2e8f0',
    maxWidth: 130,
  },
  onlineDot: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: '#10b981',
    marginRight: 5,
  },
  hostText: {
    fontSize: 9,
    fontWeight: '700',
    color: '#475569',
    flexShrink: 1,
  },
});
