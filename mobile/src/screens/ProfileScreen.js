import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  Alert,
  ActivityIndicator,
  Linking
} from 'react-native';
import { Ionicons, FontAwesome5 } from '@expo/vector-icons';
import { COLORS, CATEGORY_COLORS } from '../constants/theme';
import {
  fetchUserSkills,
  normalizeSkillQuery,
  saveUserSkill,
  deleteUserSkill
} from '../services/api';

const QUICK_SKILLS = [
  { name: 'Python', category: 'Language', color: '#f59e0b', icon: 'python' },
  { name: 'FastAPI', category: 'Framework', color: '#10b981', icon: 'bolt' },
  { name: 'PostgreSQL', category: 'Database', color: '#0ea5e9', icon: 'database' },
  { name: 'RESTful API', category: 'API', color: '#6366f1', icon: 'network-wired' },
  { name: 'Git', category: 'VCS', color: '#f97316', icon: 'git-alt' },
  { name: 'Docker', category: 'DevOps', color: '#3b82f6', icon: 'docker' },
  { name: 'Redis', category: 'Caching', color: '#f43f5e', icon: 'server' },
  { name: 'SQL', category: 'Database', color: '#06b6d4', icon: 'table' },
  { name: 'JWT', category: 'Security', color: '#8b5cf6', icon: 'key' },
  { name: 'Unit Testing', category: 'Testing', color: '#14b8a6', icon: 'vial' },
  { name: 'Clean Architecture', category: 'Architecture', color: '#d946ef', icon: 'cubes' },
  { name: 'CI/CD', category: 'DevOps', color: '#84cc16', icon: 'sync-alt' }
];

export default function ProfileScreen({ onSkillUpdated, onNavigateAnalysis }) {
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(false);
  const [skillInput, setSkillInput] = useState('');
  const [skillLevel, setSkillLevel] = useState(2);
  const [evidenceUrl, setEvidenceUrl] = useState('');
  const [experienceNotes, setExperienceNotes] = useState('');
  const [normalizing, setNormalizing] = useState(false);
  const [normResult, setNormResult] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    loadSkills();
  }, []);

  async function loadSkills() {
    setLoading(true);
    try {
      const data = await fetchUserSkills();
      setSkills(data);
    } catch (e) {
      console.warn(e);
    } finally {
      setLoading(false);
    }
  }

  async function handleNormalize(text) {
    setSkillInput(text);
    if (!text || text.trim().length < 2) {
      setNormResult(null);
      return;
    }
    setNormalizing(true);
    const result = await normalizeSkillQuery(text);
    setNormResult(result);
    setNormalizing(false);
  }

  function handleSelectQuick(name) {
    setSkillInput(name);
    handleNormalize(name);
  }

  async function handleSubmit() {
    if (!skillInput.trim()) {
      Alert.alert("Input Diperlukan", "Masukkan nama keterampilan atau teknologi.");
      return;
    }

    setSubmitting(true);
    try {
      const payload = {
        skill_input: skillInput.trim(),
        self_assessed_level: skillLevel,
        evidence_url: evidenceUrl.trim() || null,
        experience_notes: experienceNotes.trim() || null
      };

      await saveUserSkill(payload);
      Alert.alert("Sukses", `Keterampilan "${skillInput}" berhasil disimpan ke profil!`);
      setSkillInput('');
      setEvidenceUrl('');
      setExperienceNotes('');
      setNormResult(null);
      await loadSkills();
      if (onSkillUpdated) onSkillUpdated();
    } catch (e) {
      Alert.alert("Galat", e.message || "Gagal menyimpan keterampilan.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDelete(skillId, canonicalName) {
    Alert.alert(
      "Konfirmasi Hapus",
      `Hapus "${canonicalName}" dari profil Anda?`,
      [
        { text: "Batal", style: "cancel" },
        {
          text: "Hapus",
          style: "destructive",
          onPress: async () => {
            await deleteUserSkill(skillId);
            await loadSkills();
            if (onSkillUpdated) onSkillUpdated();
          }
        }
      ]
    );
  }

  const levelLabels = {
    1: { title: "Level 1: Konsep", color: COLORS.level1, desc: "Hanya Konsep (Teori)" },
    2: { title: "Level 2: Terbimbing", color: COLORS.level2, desc: "Praktisi Terbimbing (Matched)" },
    3: { title: "Level 3: Mandiri", color: COLORS.level3, desc: "Praktisi Mandiri (Bisa Debugging)" },
    4: { title: "Level 4: Mahir", color: COLORS.level4, desc: "Mahir / Optimasi Arsitektur" }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      
      {/* Hero Banner Card */}
      <View style={styles.heroCard}>
        <View style={styles.heroBadge}>
          <Ionicons name="server-outline" size={12} color="#c7d2fe" />
          <Text style={styles.heroBadgeText}>Inventaris Bukti Portofolio</Text>
        </View>
        <Text style={styles.heroTitle}>Katalog Portofolio Mandiri</Text>
        <Text style={styles.heroDesc}>
          Catat penguasaan teknologi Anda dan tautkan bukti repositori GitHub untuk validasi berbasis bukti.
        </Text>
        <View style={styles.heroStats}>
          <Text style={styles.heroStatItem}>
            <Text style={{ fontWeight: 'bold', color: '#fff' }}>{skills.length}</Text> / 12 Keahlian Acuan
          </Text>
          <Text style={styles.heroStatItem}>•</Text>
          <Text style={styles.heroStatItem}>Evidence-Backed</Text>
        </View>
      </View>

      {/* Quick Select Chips */}
      <View style={styles.card}>
        <View style={styles.cardHeader}>
          <Ionicons name="sparkles" size={14} color={COLORS.primary} />
          <Text style={styles.cardHeaderTitle}>Pintasan Cepat Teknologi (12 Acuan)</Text>
        </View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chipsScroll}>
          {QUICK_SKILLS.map((item, idx) => {
            const isRecorded = skills.some(s => s.canonical_name?.toLowerCase() === item.name.toLowerCase());
            return (
              <TouchableOpacity
                key={idx}
                onPress={() => handleSelectQuick(item.name)}
                style={[
                  styles.chip,
                  isRecorded && styles.chipActive
                ]}
              >
                <FontAwesome5 name={item.icon} size={11} color={isRecorded ? '#065f46' : item.color} />
                <Text style={[styles.chipText, isRecorded && styles.chipTextActive]}>{item.name}</Text>
                {isRecorded && <Ionicons name="checkmark-circle" size={12} color="#10b981" />}
              </TouchableOpacity>
            );
          })}
        </ScrollView>
      </View>

      {/* Input Form */}
      <View style={styles.card}>
        <Text style={styles.formSectionTitle}>
          <Ionicons name="add-circle" size={15} color={COLORS.primary} /> Input Keterampilan Baru
        </Text>

        <Text style={styles.label}>KETERAMPILAN / TEKNOLOGI *</Text>
        <TextInput
          style={styles.input}
          placeholder="Ketik: python, postgres, rest api, jwt..."
          placeholderTextColor="#94a3b8"
          value={skillInput}
          onChangeText={handleNormalize}
        />

        {/* Live Normalizer Badge */}
        {normResult && (
          <View style={[styles.normBox, normResult.matched ? styles.normBoxSuccess : styles.normBoxWarn]}>
            <Ionicons
              name={normResult.matched ? "checkmark-circle" : "alert-circle"}
              size={14}
              color={normResult.matched ? "#059669" : "#d97706"}
            />
            <Text style={styles.normText}>
              {normResult.matched 
                ? `Terpetakan: ${normResult.canonical_name} (${normResult.category})`
                : `Belum di kamus: "${normResult.cleaned}"`}
            </Text>
          </View>
        )}

        <Text style={styles.label}>TINGKAT KEMAHIRAN (SELF-ASSESSMENT) *</Text>
        <View style={styles.levelButtonsRow}>
          {[1, 2, 3, 4].map(lvl => (
            <TouchableOpacity
              key={lvl}
              onPress={() => setSkillLevel(lvl)}
              style={[
                styles.levelBtn,
                skillLevel === lvl && { backgroundColor: levelLabels[lvl].color, borderColor: levelLabels[lvl].color }
              ]}
            >
              <Text style={[styles.levelBtnText, skillLevel === lvl && { color: '#ffffff', fontWeight: 'bold' }]}>
                Lvl {lvl}
              </Text>
            </TouchableOpacity>
          ))}
        </View>
        <Text style={styles.levelDescText}>{levelLabels[skillLevel].desc}</Text>

        <Text style={styles.label}>TAUTAN BUKTI GITHUB (OPSIONAL)</Text>
        <View style={styles.inputWithIcon}>
          <FontAwesome5 name="github" size={14} color="#64748b" style={styles.inputIcon} />
          <TextInput
            style={[styles.input, { paddingLeft: 34 }]}
            placeholder="https://github.com/username/repo-project"
            placeholderTextColor="#94a3b8"
            value={evidenceUrl}
            onChangeText={setEvidenceUrl}
            autoCapitalize="none"
          />
        </View>

        <Text style={styles.label}>CATATAN PENGALAMAN (OPSIONAL)</Text>
        <TextInput
          style={[styles.input, { height: 60, textAlignVertical: 'top' }]}
          placeholder="Misal: Implementasi CRUD asynchronous, indexing..."
          placeholderTextColor="#94a3b8"
          value={experienceNotes}
          onChangeText={setExperienceNotes}
          multiline
        />

        <TouchableOpacity
          onPress={handleSubmit}
          disabled={submitting}
          style={styles.submitBtn}
        >
          {submitting ? (
            <ActivityIndicator color="#ffffff" size="small" />
          ) : (
            <>
              <Ionicons name="save" size={15} color="#ffffff" />
              <Text style={styles.submitBtnText}>Simpan ke Profil Saya</Text>
            </>
          )}
        </TouchableOpacity>
      </View>

      {/* Recorded Skills List */}
      <View style={styles.card}>
        <View style={styles.listHeader}>
          <Text style={styles.cardHeaderTitle}>Keterampilan Tercatat ({skills.length})</Text>
          <Text style={styles.listSubBadge}>12 Standar Acuan</Text>
        </View>

        {loading ? (
          <ActivityIndicator color={COLORS.primary} size="small" style={{ marginVertical: 20 }} />
        ) : skills.length === 0 ? (
          <View style={styles.emptyBox}>
            <Ionicons name="folder-open-outline" size={32} color="#cbd5e1" />
            <Text style={styles.emptyText}>Belum ada keterampilan dicatat.</Text>
            <Text style={styles.emptySubText}>Gunakan pintasan di atas untuk mengisi profil Anda.</Text>
          </View>
        ) : (
          skills.map((s, index) => {
            const lvl = s.self_assessed_level || 1;
            const lvlColor = levelLabels[lvl]?.color || COLORS.level1;
            const catColors = CATEGORY_COLORS[s.category] || { bg: '#f1f5f9', text: '#475569', border: '#e2e8f0' };

            return (
              <View key={s.skill_id || index} style={[styles.skillItem, { borderLeftColor: lvlColor, borderLeftWidth: 4 }]}>
                <View style={{ flex: 1 }}>
                  <View style={styles.skillRowHeader}>
                    <Text style={styles.skillName}>{s.canonical_name}</Text>
                    <View style={[styles.catBadge, { backgroundColor: catColors.bg, borderColor: catColors.border }]}>
                      <Text style={[styles.catBadgeText, { color: catColors.text }]}>{s.category}</Text>
                    </View>
                    <View style={[styles.levelBadge, { backgroundColor: lvlColor + '20', borderColor: lvlColor }]}>
                      <Text style={[styles.levelBadgeText, { color: lvlColor }]}>Lvl {lvl}</Text>
                    </View>
                  </View>

                  {s.evidence_url && (
                    <TouchableOpacity
                      onPress={() => Linking.openURL(s.evidence_url)}
                      style={styles.evidenceLink}
                    >
                      <FontAwesome5 name="github" size={11} color={COLORS.primary} />
                      <Text style={styles.evidenceLinkText} numberOfLines={1}>
                        {s.evidence_url}
                      </Text>
                    </TouchableOpacity>
                  )}

                  {s.experience_notes ? (
                    <Text style={styles.notesText} numberOfLines={2}>
                      {s.experience_notes}
                    </Text>
                  ) : null}
                </View>

                <TouchableOpacity
                  onPress={() => handleDelete(s.skill_id, s.canonical_name)}
                  style={styles.deleteBtn}
                >
                  <Ionicons name="trash-outline" size={16} color="#f43f5e" />
                </TouchableOpacity>
              </View>
            );
          })
        )}

        {/* CTA to Analysis Tab */}
        {skills.length > 0 && onNavigateAnalysis && (
          <TouchableOpacity
            style={styles.gotoAnalysisBtn}
            onPress={onNavigateAnalysis}
          >
            <Text style={styles.gotoAnalysisText}>Lanjut ke Analisis Kesenjangan</Text>
            <Ionicons name="arrow-forward" size={16} color="#ffffff" style={{ marginLeft: 6 }} />
          </TouchableOpacity>
        )}
      </View>

    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: COLORS.bg },
  content: { padding: 16, paddingBottom: 40 },
  heroCard: {
    backgroundColor: '#1e1b4b',
    borderRadius: 20,
    padding: 18,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: '#312e81',
  },
  heroBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(99, 102, 241, 0.25)',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 20,
    alignSelf: 'flex-start',
    gap: 4,
    marginBottom: 8
  },
  heroBadgeText: { color: '#c7d2fe', fontSize: 10, fontWeight: 'bold' },
  heroTitle: { color: '#ffffff', fontSize: 18, fontWeight: '800', marginBottom: 4 },
  heroDesc: { color: '#cbd5e1', fontSize: 11, lineHeight: 16 },
  heroStats: {
    flexDirection: 'row',
    gap: 8,
    marginTop: 12,
    paddingTop: 10,
    borderTopWidth: 1,
    borderTopColor: 'rgba(255,255,255,0.1)'
  },
  heroStatItem: { color: '#a5b4fc', fontSize: 11 },
  card: {
    backgroundColor: '#ffffff',
    borderRadius: 18,
    padding: 16,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: '#e2e8f0',
    shadowColor: '#0f172a',
    shadowOpacity: 0.04,
    shadowRadius: 8,
    elevation: 2
  },
  cardHeader: { flexDirection: 'row', alignItems: 'center', gap: 6, marginBottom: 10 },
  cardHeaderTitle: { fontSize: 13, fontWeight: '800', color: '#0f172a' },
  chipsScroll: { flexDirection: 'row', paddingVertical: 2 },
  chip: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f8fafc',
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#e2e8f0',
    marginRight: 8,
    gap: 5
  },
  chipActive: {
    backgroundColor: '#ecfdf5',
    borderColor: '#a7f3d0'
  },
  chipText: { fontSize: 11, fontWeight: '600', color: '#334155' },
  chipTextActive: { color: '#065f46', fontWeight: 'bold' },
  formSectionTitle: { fontSize: 13, fontWeight: '800', color: '#0f172a', marginBottom: 12 },
  label: { fontSize: 10, fontWeight: 'bold', color: '#475569', letterSpacing: 0.5, marginTop: 10, marginBottom: 4 },
  input: {
    backgroundColor: '#ffffff',
    borderWidth: 1,
    borderColor: '#cbd5e1',
    borderRadius: 12,
    paddingHorizontal: 12,
    paddingVertical: 9,
    fontSize: 12,
    color: '#0f172a'
  },
  inputWithIcon: { position: 'relative', justifyContent: 'center' },
  inputIcon: { position: 'absolute', left: 12, zIndex: 1 },
  normBox: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 8,
    borderRadius: 10,
    borderWidth: 1,
    marginTop: 6,
    gap: 6
  },
  normBoxSuccess: { backgroundColor: '#ecfdf5', borderColor: '#a7f3d0' },
  normBoxWarn: { backgroundColor: '#fffbeb', borderColor: '#fde68a' },
  normText: { fontSize: 11, color: '#334155', flex: 1, fontWeight: '500' },
  levelButtonsRow: { flexDirection: 'row', gap: 6, marginTop: 2 },
  levelBtn: {
    flex: 1,
    paddingVertical: 7,
    borderRadius: 10,
    borderWidth: 1,
    borderColor: '#cbd5e1',
    alignItems: 'center',
    backgroundColor: '#f8fafc'
  },
  levelBtnText: { fontSize: 11, color: '#475569', fontWeight: '600' },
  levelDescText: { fontSize: 10, color: '#64748b', marginTop: 4, fontStyle: 'italic' },
  submitBtn: {
    backgroundColor: COLORS.primary,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 11,
    borderRadius: 14,
    marginTop: 14,
    gap: 6,
    shadowColor: COLORS.primary,
    shadowOpacity: 0.3,
    shadowRadius: 6,
    elevation: 3
  },
  submitBtnText: { color: '#ffffff', fontSize: 12, fontWeight: 'bold' },
  listHeader: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 },
  listSubBadge: { fontSize: 10, fontWeight: 'bold', color: COLORS.primary, backgroundColor: '#eef2ff', paddingHorizontal: 8, paddingVertical: 2, borderRadius: 10 },
  emptyBox: { alignItems: 'center', paddingVertical: 24 },
  emptyText: { fontSize: 12, fontWeight: 'bold', color: '#64748b', marginTop: 6 },
  emptySubText: { fontSize: 10, color: '#94a3b8', marginTop: 2 },
  skillItem: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#e2e8f0',
    padding: 10,
    marginBottom: 8,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between'
  },
  skillRowHeader: { flexDirection: 'row', alignItems: 'center', gap: 6, flexWrap: 'wrap' },
  skillName: { fontSize: 12, fontWeight: 'bold', color: '#0f172a' },
  catBadge: { paddingHorizontal: 6, paddingVertical: 1, borderRadius: 6, borderWidth: 1 },
  catBadgeText: { fontSize: 9, fontWeight: 'bold' },
  levelBadge: { paddingHorizontal: 6, paddingVertical: 1, borderRadius: 6, borderWidth: 1 },
  levelBadgeText: { fontSize: 9, fontWeight: '800' },
  evidenceLink: { flexDirection: 'row', alignItems: 'center', gap: 4, marginTop: 4 },
  evidenceLinkText: { fontSize: 10, color: COLORS.primary, textDecorationLine: 'underline' },
  notesText: { fontSize: 10, color: '#64748b', marginTop: 3 },
  deleteBtn: { padding: 6, borderRadius: 8, backgroundColor: '#fff1f2' },
  gotoAnalysisBtn: {
    backgroundColor: COLORS.primary,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 12,
    borderRadius: 12,
    marginTop: 14,
    shadowColor: COLORS.primary,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.25,
    shadowRadius: 5,
    elevation: 3
  },
  gotoAnalysisText: {
    color: '#ffffff',
    fontSize: 13,
    fontWeight: '700'
  }
});
