import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  ActivityIndicator,
  Alert
} from 'react-native';
import { Ionicons, FontAwesome5, MaterialCommunityIcons } from '@expo/vector-icons';
import { COLORS, CATEGORY_COLORS } from '../constants/theme';
import { executeGapAnalysis, addLearningPlanItem } from '../services/api';

export default function AnalysisScreen({ onNavigateRoadmap }) {
  const [method, setMethod] = useState('Rule-Based Baseline'); // or 'Simple Coverage'
  const [loading, setLoading] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [addingSkillId, setAddingSkillId] = useState(null);

  useEffect(() => {
    // Auto-run analysis initially so user gets instant feedback
    runAnalysis();
  }, [method]);

  async function runAnalysis() {
    setLoading(true);
    try {
      const res = await executeGapAnalysis(1, method);
      setAnalysisResult(res);
    } catch (e) {
      Alert.alert("Gagal Analisis", "Tidak dapat menghubungi server analisis: " + e.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleAddToRoadmap(skill) {
    setAddingSkillId(skill.skill_id);
    try {
      await addLearningPlanItem(skill.skill_id, 1);
      Alert.alert(
        "Ditambahkan ke Roadmap",
        `Keahlian ${skill.canonical_name} telah ditambahkan ke Rencana Belajar Anda.`,
        [
          { text: "Tetap di Sini", style: "cancel" },
          { text: "Buka Roadmap", onPress: () => onNavigateRoadmap && onNavigateRoadmap() }
        ]
      );
    } catch (e) {
      Alert.alert("Error", "Gagal menambahkan ke roadmap: " + e.message);
    } finally {
      setAddingSkillId(null);
    }
  }

  // Calculate quick stats
  const details = analysisResult?.details || [];
  const matchedCount = details.filter(d => d.result_status === 'Matched').length;
  const criticalGapCount = details.filter(d => d.result_status === 'Missing Gap').length;
  const needVerifyCount = details.filter(d => d.result_status === 'Needs Verification').length;

  const weightedScore = analysisResult ? Math.round(analysisResult.weighted_coverage_score || 0) : 0;
  const simpleScore = analysisResult ? Math.round(analysisResult.simple_coverage_score || 0) : 0;

  function getVerdictText(score) {
    if (score >= 80) return { title: 'Sangat Siap (Job Ready)', color: COLORS.accentEmerald, desc: 'Profil Anda telah memenuhi mayoritas kebutuhan utama Junior Backend Developer.' };
    if (score >= 50) return { title: 'Cukup Siap (Moderate Gap)', color: COLORS.accentAmber, desc: 'Sebagian fondasi terpenuhi, namun beberapa keahlian wajib masih perlu diperkuat.' };
    return { title: 'Kesenjangan Signifikan', color: COLORS.accentRose, desc: 'Dibutuhkan pembelajaran terarah pada keahlian inti backend (Python, FastAPI, SQL, Git).' };
  }

  const verdict = getVerdictText(weightedScore);

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Target Role & Method Selector Card */}
      <View style={styles.selectorCard}>
        <View style={styles.roleRow}>
          <Ionicons name="briefcase" size={16} color={COLORS.primary} />
          <Text style={styles.roleText}>Sasaran: Junior Backend Developer</Text>
        </View>

        <Text style={styles.sectionLabel}>Metode Komputasi Kesenjangan:</Text>
        <View style={styles.methodToggleRow}>
          <TouchableOpacity
            style={[
              styles.methodBtn,
              method === 'Rule-Based Baseline' && styles.methodBtnActive
            ]}
            onPress={() => setMethod('Rule-Based Baseline')}
          >
            <Ionicons
              name="analytics"
              size={14}
              color={method === 'Rule-Based Baseline' ? '#ffffff' : COLORS.textMuted}
            />
            <Text
              style={[
                styles.methodBtnText,
                method === 'Rule-Based Baseline' && styles.methodBtnTextActive
              ]}
            >
              Rule-Based (w=2)
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[
              styles.methodBtn,
              method === 'Simple Coverage' && styles.methodBtnActive
            ]}
            onPress={() => setMethod('Simple Coverage')}
          >
            <Ionicons
              name="calculator"
              size={14}
              color={method === 'Simple Coverage' ? '#ffffff' : COLORS.textMuted}
            />
            <Text
              style={[
                styles.methodBtnText,
                method === 'Simple Coverage' && styles.methodBtnTextActive
              ]}
            >
              Simple (Rata)
            </Text>
          </TouchableOpacity>
        </View>

        <TouchableOpacity
          style={styles.runButton}
          onPress={runAnalysis}
          disabled={loading}
        >
          {loading ? (
            <ActivityIndicator size="small" color="#ffffff" />
          ) : (
            <>
              <Ionicons name="refresh" size={16} color="#ffffff" style={{ marginRight: 6 }} />
              <Text style={styles.runButtonText}>Jalankan Ulang Analisis</Text>
            </>
          )}
        </TouchableOpacity>
      </View>

      {/* Cockpit Gauge Card */}
      {analysisResult && (
        <View style={styles.cockpitCard}>
          <View style={styles.cockpitTop}>
            <View>
              <Text style={styles.cockpitSubtitle}>HASIL SKOR KELAYAKAN</Text>
              <Text style={styles.cockpitRole}>Junior Backend Developer</Text>
            </View>
            <View style={[styles.verdictBadge, { backgroundColor: verdict.color + '20', borderColor: verdict.color }]}>
              <Text style={[styles.verdictBadgeText, { color: verdict.color }]}>{verdict.title}</Text>
            </View>
          </View>

          {/* Dual Score Meters */}
          <View style={styles.dualScoreRow}>
            {/* Primary: Weighted Score */}
            <View style={styles.scoreBoxMain}>
              <Text style={styles.scoreBoxTitle}>Skor Tertimbang (Acuan)</Text>
              <View style={styles.bigScoreRow}>
                <Text style={styles.bigScoreNum}>{weightedScore}</Text>
                <Text style={styles.bigScorePercent}>%</Text>
              </View>
              <View style={styles.progressBarBg}>
                <View style={[styles.progressBarFill, { width: `${weightedScore}%`, backgroundColor: COLORS.accentEmerald }]} />
              </View>
              <Text style={styles.scoreBoxNote}>Bobot w=2 (Mandatory) + w=1 (Preferred)</Text>
            </View>

            {/* Secondary: Simple Score */}
            <View style={styles.scoreBoxSecondary}>
              <Text style={styles.scoreBoxTitle}>Simple Coverage</Text>
              <View style={styles.subScoreRow}>
                <Text style={styles.subScoreNum}>{simpleScore}</Text>
                <Text style={styles.subScorePercent}>%</Text>
              </View>
              <View style={styles.progressBarBg}>
                <View style={[styles.progressBarFill, { width: `${simpleScore}%`, backgroundColor: COLORS.accentSky }]} />
              </View>
              <Text style={styles.scoreBoxNote}>Tanpa bobot kepentingan</Text>
            </View>
          </View>

          {/* Metric Badges */}
          <View style={styles.counterRow}>
            <View style={[styles.counterBox, { backgroundColor: '#ecfdf5', borderColor: '#a7f3d0' }]}>
              <Text style={[styles.counterNum, { color: '#059669' }]}>{matchedCount}</Text>
              <Text style={[styles.counterLabel, { color: '#065f46' }]}>Terpenuhi</Text>
            </View>

            <View style={[styles.counterBox, { backgroundColor: '#fef2f2', borderColor: '#fecaca' }]}>
              <Text style={[styles.counterNum, { color: '#dc2626' }]}>{criticalGapCount}</Text>
              <Text style={[styles.counterLabel, { color: '#991b1b' }]}>Kesenjangan Wajib</Text>
            </View>

            <View style={[styles.counterBox, { backgroundColor: '#fffbeb', borderColor: '#fde68a' }]}>
              <Text style={[styles.counterNum, { color: '#d97706' }]}>{needVerifyCount}</Text>
              <Text style={[styles.counterLabel, { color: '#92400e' }]}>Kesenjangan Pilihan</Text>
            </View>
          </View>

          <Text style={styles.cockpitDesc}>{verdict.desc}</Text>
        </View>
      )}

      {/* Comparison Analysis Notice */}
      <View style={styles.academicNotice}>
        <Ionicons name="information-circle" size={18} color="#4338ca" style={{ marginRight: 8, marginTop: 2 }} />
        <View style={{ flex: 1 }}>
          <Text style={styles.noticeTitle}>Catatan Metodologis Skripsi</Text>
          <Text style={styles.noticeText}>
            Metode <Text style={{ fontWeight: '700' }}>Rule-Based Weighted Baseline</Text> membedakan keahlian mutlak (Mandatory, 16 poin) dari keahlian pendukung (Preferred, 4 poin), mencegah ilusi kelayakan pada sistem penilaian sederhana.
          </Text>
        </View>
      </View>

      {/* Detailed Gap Matrix */}
      <View style={styles.matrixHeader}>
        <Text style={styles.matrixTitle}>Matriks Pemenuhan Keterampilan ({details.length})</Text>
        <Text style={styles.matrixSubtitle}>Perbandingan Standar Acuan vs Tingkat Pengguna</Text>
      </View>

      <View style={styles.matrixList}>
        {details.map((item, index) => {
          const isMatched = item.result_status === 'Matched';
          const isMissing = item.result_status === 'Missing Gap';
          const isMandatory = item.required_importance === 'Mandatory';

          const catColor = CATEGORY_COLORS[item.category] || { bg: '#f1f5f9', text: '#334155', border: '#cbd5e1' };

          return (
            <View
              key={item.skill_id || index}
              style={[
                styles.matrixCard,
                isMatched && styles.matrixCardMatched,
                isMissing && styles.matrixCardMissing,
                !isMatched && !isMissing && styles.matrixCardVerify
              ]}
            >
              {/* Top Row: Skill ID, Name & Status Pill */}
              <View style={styles.cardHeaderRow}>
                <View style={styles.nameBlock}>
                  <View style={styles.miniIdBadge}>
                    <Text style={styles.miniIdText}>{item.skill_id}</Text>
                  </View>
                  <Text style={styles.skillItemName}>{item.canonical_name}</Text>
                </View>

                {/* Status Pill */}
                <View
                  style={[
                    styles.statusPill,
                    isMatched && { backgroundColor: '#ecfdf5', borderColor: '#6ee7b7' },
                    isMissing && { backgroundColor: '#fef2f2', borderColor: '#fca5a5' },
                    !isMatched && !isMissing && { backgroundColor: '#fffbeb', borderColor: '#fcd34d' }
                  ]}
                >
                  <Ionicons
                    name={isMatched ? 'checkmark-circle' : isMissing ? 'close-circle' : 'alert-circle'}
                    size={12}
                    color={isMatched ? '#059669' : isMissing ? '#dc2626' : '#d97706'}
                    style={{ marginRight: 4 }}
                  />
                  <Text
                    style={[
                      styles.statusPillText,
                      { color: isMatched ? '#047857' : isMissing ? '#b91c1c' : '#b45309' }
                    ]}
                  >
                    {isMatched ? 'Terpenuhi' : isMissing ? 'Kesenjangan Kritis' : 'Perlu Diverifikasi'}
                  </Text>
                </View>
              </View>

              {/* Badges: Category & Importance */}
              <View style={styles.badgeRow}>
                <View style={[styles.catBadge, { backgroundColor: catColor.bg, borderColor: catColor.border }]}>
                  <Text style={[styles.catBadgeText, { color: catColor.text }]}>{item.category}</Text>
                </View>

                <View
                  style={[
                    styles.weightBadge,
                    isMandatory ? { backgroundColor: '#fef2f2', borderColor: '#fecaca' } : { backgroundColor: '#fffbeb', borderColor: '#fde68a' }
                  ]}
                >
                  <Text
                    style={[
                      styles.weightBadgeText,
                      { color: isMandatory ? '#b91c1c' : '#b45309' }
                    ]}
                  >
                    {isMandatory ? 'Wajib (w = 2)' : 'Pilihan (w = 1)'}
                  </Text>
                </View>

                {item.priority_level && (
                  <View style={styles.priorityBadge}>
                    <Text style={styles.priorityText}>Prioritas: {item.priority_level}</Text>
                  </View>
                )}
              </View>

              {/* Levels Comparison Bar */}
              <View style={styles.levelCompareBox}>
                <View style={styles.levelCol}>
                  <Text style={styles.levelColLabel}>Standar Acuan</Text>
                  <Text style={styles.levelColVal}>Level 2 (Terbimbing)</Text>
                </View>
                <Ionicons name="arrow-forward" size={14} color={COLORS.textSub} style={{ marginHorizontal: 8 }} />
                <View style={styles.levelCol}>
                  <Text style={styles.levelColLabel}>Tingkat Pengguna</Text>
                  <Text
                    style={[
                      styles.levelColVal,
                      { color: isMatched ? COLORS.accentEmerald : COLORS.accentRose, fontWeight: '700' }
                    ]}
                  >
                    {item.user_level ? `Level ${item.user_level}` : 'Belum Ada (Level 0)'}
                  </Text>
                </View>
              </View>

              {/* Explanation Text */}
              <Text style={styles.explanationText}>{item.explanation}</Text>

              {/* Action for Missing / Verification Gaps */}
              {!isMatched && (
                <TouchableOpacity
                  style={styles.addRoadmapBtn}
                  onPress={() => handleAddToRoadmap(item)}
                  disabled={addingSkillId === item.skill_id}
                >
                  {addingSkillId === item.skill_id ? (
                    <ActivityIndicator size="small" color="#4f46e5" />
                  ) : (
                    <>
                      <Ionicons name="add-circle" size={15} color="#4f46e5" style={{ marginRight: 6 }} />
                      <Text style={styles.addRoadmapBtnText}>+ Tambahkan ke Rencana Belajar</Text>
                    </>
                  )}
                </TouchableOpacity>
              )}
            </View>
          );
        })}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.bg,
  },
  content: {
    padding: 16,
    paddingBottom: 40,
  },
  selectorCard: {
    backgroundColor: '#ffffff',
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
    borderColor: '#e2e8f0',
    marginBottom: 16,
    shadowColor: '#0f172a',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.04,
    shadowRadius: 6,
    elevation: 2,
  },
  roleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  roleText: {
    fontSize: 13,
    fontWeight: '700',
    color: COLORS.primary,
    marginLeft: 6,
  },
  sectionLabel: {
    fontSize: 11,
    fontWeight: '700',
    color: COLORS.textMuted,
    textTransform: 'uppercase',
    marginBottom: 8,
  },
  methodToggleRow: {
    flexDirection: 'row',
    backgroundColor: '#f1f5f9',
    borderRadius: 10,
    padding: 4,
    marginBottom: 12,
  },
  methodBtn: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 8,
    borderRadius: 8,
  },
  methodBtnActive: {
    backgroundColor: COLORS.primary,
    shadowColor: COLORS.primary,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.2,
    shadowRadius: 4,
    elevation: 2,
  },
  methodBtnText: {
    fontSize: 12,
    fontWeight: '600',
    color: COLORS.textMuted,
    marginLeft: 6,
  },
  methodBtnTextActive: {
    color: '#ffffff',
    fontWeight: '700',
  },
  runButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: COLORS.primary,
    paddingVertical: 11,
    borderRadius: 10,
  },
  runButtonText: {
    color: '#ffffff',
    fontSize: 13,
    fontWeight: '700',
  },
  cockpitCard: {
    backgroundColor: '#0f172a',
    borderRadius: 18,
    padding: 18,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 6 },
    shadowOpacity: 0.15,
    shadowRadius: 12,
    elevation: 4,
  },
  cockpitTop: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 16,
  },
  cockpitSubtitle: {
    fontSize: 9,
    fontWeight: '800',
    color: '#94a3b8',
    letterSpacing: 1,
  },
  cockpitRole: {
    fontSize: 15,
    fontWeight: '800',
    color: '#ffffff',
    marginTop: 2,
  },
  verdictBadge: {
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
    borderWidth: 1,
  },
  verdictBadgeText: {
    fontSize: 10,
    fontWeight: '700',
  },
  dualScoreRow: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 16,
  },
  scoreBoxMain: {
    flex: 1.2,
    backgroundColor: '#1e293b',
    borderRadius: 12,
    padding: 12,
    borderWidth: 1,
    borderColor: '#334155',
  },
  scoreBoxSecondary: {
    flex: 1,
    backgroundColor: '#1e293b',
    borderRadius: 12,
    padding: 12,
    borderWidth: 1,
    borderColor: '#334155',
  },
  scoreBoxTitle: {
    fontSize: 10,
    fontWeight: '700',
    color: '#94a3b8',
    marginBottom: 4,
  },
  bigScoreRow: {
    flexDirection: 'row',
    alignItems: 'baseline',
    marginBottom: 6,
  },
  bigScoreNum: {
    fontSize: 32,
    fontWeight: '900',
    color: '#10b981',
  },
  bigScorePercent: {
    fontSize: 16,
    fontWeight: '800',
    color: '#10b981',
    marginLeft: 2,
  },
  subScoreRow: {
    flexDirection: 'row',
    alignItems: 'baseline',
    marginBottom: 6,
  },
  subScoreNum: {
    fontSize: 26,
    fontWeight: '800',
    color: '#38bdf8',
  },
  subScorePercent: {
    fontSize: 14,
    fontWeight: '700',
    color: '#38bdf8',
    marginLeft: 2,
  },
  progressBarBg: {
    height: 6,
    backgroundColor: '#334155',
    borderRadius: 3,
    overflow: 'hidden',
    marginBottom: 6,
  },
  progressBarFill: {
    height: '100%',
    borderRadius: 3,
  },
  scoreBoxNote: {
    fontSize: 9,
    color: '#64748b',
  },
  counterRow: {
    flexDirection: 'row',
    gap: 8,
    marginBottom: 12,
  },
  counterBox: {
    flex: 1,
    borderRadius: 8,
    paddingVertical: 8,
    paddingHorizontal: 4,
    alignItems: 'center',
    borderWidth: 1,
  },
  counterNum: {
    fontSize: 16,
    fontWeight: '800',
  },
  counterLabel: {
    fontSize: 9,
    fontWeight: '600',
    marginTop: 2,
    textAlign: 'center',
  },
  cockpitDesc: {
    fontSize: 11,
    color: '#cbd5e1',
    lineHeight: 16,
  },
  academicNotice: {
    flexDirection: 'row',
    backgroundColor: '#eef2ff',
    borderRadius: 12,
    padding: 12,
    borderWidth: 1,
    borderColor: '#c7d2fe',
    marginBottom: 16,
  },
  noticeTitle: {
    fontSize: 12,
    fontWeight: '700',
    color: '#3730a3',
    marginBottom: 2,
  },
  noticeText: {
    fontSize: 11,
    color: '#4338ca',
    lineHeight: 16,
  },
  matrixHeader: {
    marginBottom: 12,
  },
  matrixTitle: {
    fontSize: 15,
    fontWeight: '800',
    color: COLORS.textMain,
  },
  matrixSubtitle: {
    fontSize: 11,
    color: COLORS.textMuted,
    marginTop: 2,
  },
  matrixList: {
    gap: 12,
  },
  matrixCard: {
    backgroundColor: '#ffffff',
    borderRadius: 14,
    padding: 14,
    borderWidth: 1,
    borderColor: '#e2e8f0',
    shadowColor: '#0f172a',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.04,
    shadowRadius: 5,
    elevation: 2,
  },
  matrixCardMatched: {
    borderLeftWidth: 4,
    borderLeftColor: COLORS.accentEmerald,
  },
  matrixCardMissing: {
    borderLeftWidth: 4,
    borderLeftColor: COLORS.accentRose,
  },
  matrixCardVerify: {
    borderLeftWidth: 4,
    borderLeftColor: COLORS.accentAmber,
  },
  cardHeaderRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  nameBlock: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  miniIdBadge: {
    backgroundColor: '#f1f5f9',
    paddingHorizontal: 5,
    paddingVertical: 2,
    borderRadius: 4,
    marginRight: 6,
  },
  miniIdText: {
    fontSize: 9,
    fontWeight: '700',
    color: '#475569',
  },
  skillItemName: {
    fontSize: 15,
    fontWeight: '800',
    color: COLORS.textMain,
  },
  statusPill: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    borderWidth: 1,
  },
  statusPillText: {
    fontSize: 10,
    fontWeight: '700',
  },
  badgeRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 6,
    marginBottom: 10,
  },
  catBadge: {
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 5,
    borderWidth: 1,
  },
  catBadgeText: {
    fontSize: 9,
    fontWeight: '700',
  },
  weightBadge: {
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 5,
    borderWidth: 1,
  },
  weightBadgeText: {
    fontSize: 9,
    fontWeight: '700',
  },
  priorityBadge: {
    backgroundColor: '#fef2f2',
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 5,
    borderWidth: 1,
    borderColor: '#fca5a5',
  },
  priorityText: {
    fontSize: 9,
    fontWeight: '700',
    color: '#b91c1c',
  },
  levelCompareBox: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f8fafc',
    borderRadius: 8,
    padding: 8,
    borderWidth: 1,
    borderColor: '#f1f5f9',
    marginBottom: 8,
  },
  levelCol: {
    flex: 1,
  },
  levelColLabel: {
    fontSize: 8,
    fontWeight: '700',
    color: COLORS.textSub,
    textTransform: 'uppercase',
  },
  levelColVal: {
    fontSize: 11,
    fontWeight: '600',
    color: COLORS.textMain,
    marginTop: 1,
  },
  explanationText: {
    fontSize: 11,
    color: COLORS.textMuted,
    lineHeight: 16,
    marginBottom: 8,
  },
  addRoadmapBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#eef2ff',
    paddingVertical: 8,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#c7d2fe',
    marginTop: 4,
  },
  addRoadmapBtnText: {
    fontSize: 11,
    fontWeight: '700',
    color: '#4338ca',
  },
});
