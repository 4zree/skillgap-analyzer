import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  ActivityIndicator,
  Alert,
  Linking,
  Modal,
  TextInput
} from 'react-native';
import { Ionicons, FontAwesome5 } from '@expo/vector-icons';
import { COLORS, CATEGORY_COLORS } from '../constants/theme';
import {
  fetchLearningPlan,
  updatePlanItemStatus,
  deletePlanItem,
  addLearningPlanItem
} from '../services/api';

const CANONICAL_ITEMS = [
  { id: 'SKL-01', name: 'Python', url: 'https://docs.python.org/3/tutorial/' },
  { id: 'SKL-02', name: 'FastAPI', url: 'https://fastapi.tiangolo.com/tutorial/' },
  { id: 'SKL-03', name: 'PostgreSQL', url: 'https://www.postgresql.org/docs/' },
  { id: 'SKL-04', name: 'RESTful API', url: 'https://restfulapi.net/' },
  { id: 'SKL-05', name: 'Git', url: 'https://git-scm.com/doc' },
  { id: 'SKL-06', name: 'SQL', url: 'https://www.w3schools.com/sql/' },
  { id: 'SKL-07', name: 'JWT', url: 'https://jwt.io/introduction' },
  { id: 'SKL-08', name: 'Docker', url: 'https://docs.docker.com/get-started/' },
  { id: 'SKL-09', name: 'Redis', url: 'https://redis.io/docs/' },
  { id: 'SKL-10', name: 'Unit Testing', url: 'https://docs.pytest.org/en/stable/' },
  { id: 'SKL-11', name: 'Clean Architecture', url: 'https://blog.cleancoder.com/' },
  { id: 'SKL-12', name: 'CI/CD', url: 'https://docs.github.com/en/actions' }
];

export default function RoadmapScreen() {
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);
  const [filterStatus, setFilterStatus] = useState('ALL'); // ALL, IN_PROGRESS, TO_DO, COMPLETED
  const [modalVisible, setModalVisible] = useState(false);
  const [selectedSkillId, setSelectedSkillId] = useState('SKL-01');
  const [targetWeekInput, setTargetWeekInput] = useState('1');
  const [submittingAdd, setSubmittingAdd] = useState(false);

  useEffect(() => {
    loadPlan();
  }, []);

  async function loadPlan() {
    setLoading(true);
    try {
      const data = await fetchLearningPlan(1);
      setPlan(data);
    } catch (e) {
      console.warn("Failed to load plan:", e);
    } finally {
      setLoading(false);
    }
  }

  async function handleStatusChange(item, newStatus) {
    // Optimistic UI update
    const prevItems = plan?.items || [];
    const updated = prevItems.map(it => it.id === item.id ? { ...it, status: newStatus } : it);
    setPlan({ ...plan, items: updated });

    try {
      await updatePlanItemStatus(item.id, newStatus);
    } catch (e) {
      Alert.alert("Gagal Memperbarui", "Tidak dapat menyimpan perubahan status.");
      setPlan({ ...plan, items: prevItems });
    }
  }

  async function handleDelete(item) {
    Alert.alert(
      "Hapus Modul",
      `Apakah Anda yakin ingin menghapus ${item.canonical_name} dari rencana belajar?`,
      [
        { text: "Batal", style: "cancel" },
        {
          text: "Hapus",
          style: "destructive",
          onPress: async () => {
            const prevItems = plan?.items || [];
            setPlan({ ...plan, items: prevItems.filter(it => it.id !== item.id) });
            try {
              await deletePlanItem(item.id);
            } catch (e) {
              setPlan({ ...plan, items: prevItems });
              Alert.alert("Error", "Gagal menghapus modul dari server.");
            }
          }
        }
      ]
    );
  }

  async function handleAddModule() {
    const weekNum = parseInt(targetWeekInput, 10);
    if (isNaN(weekNum) || weekNum < 1) {
      Alert.alert("Input Salah", "Target minggu harus berupa angka positif (contoh: 1, 2, 3).");
      return;
    }

    setSubmittingAdd(true);
    try {
      await addLearningPlanItem(selectedSkillId, weekNum);
      setModalVisible(false);
      loadPlan();
    } catch (e) {
      Alert.alert("Error", "Gagal menambahkan modul: " + e.message);
    } finally {
      setSubmittingAdd(false);
    }
  }

  function handleOpenDoc(url) {
    if (!url) return;
    Linking.openURL(url).catch(err => {
      Alert.alert("Gagal Membuka Link", "Tidak dapat membuka URL browser: " + err.message);
    });
  }

  const items = plan?.items || [];
  const totalCount = items.length;
  const completedCount = items.filter(it => it.status === 'Completed').length;
  const inProgressCount = items.filter(it => it.status === 'In Progress').length;
  const todoCount = items.filter(it => it.status === 'To Do').length;

  const progressPercent = totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0;

  const filteredItems = items.filter(it => {
    if (filterStatus === 'COMPLETED') return it.status === 'Completed';
    if (filterStatus === 'IN_PROGRESS') return it.status === 'In Progress';
    if (filterStatus === 'TO_DO') return it.status === 'To Do';
    return true;
  });

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Progress Dashboard Header */}
      <View style={styles.dashboardCard}>
        <View style={styles.dashHeaderRow}>
          <View>
            <Text style={styles.dashSub}>ROADMAP BELAJAR</Text>
            <Text style={styles.dashTitle}>Junior Backend Developer</Text>
          </View>
          <View style={styles.progressCircleBadge}>
            <Text style={styles.progressCircleVal}>{progressPercent}%</Text>
            <Text style={styles.progressCircleSub}>SELESAI</Text>
          </View>
        </View>

        {/* Progress Bar */}
        <View style={styles.progressBarTrack}>
          <View style={[styles.progressBarThumb, { width: `${progressPercent}%` }]} />
        </View>

        {/* Stats Row */}
        <View style={styles.statsRow}>
          <View style={styles.statBox}>
            <Text style={styles.statVal}>{totalCount}</Text>
            <Text style={styles.statLabel}>Total Modul</Text>
          </View>
          <View style={styles.statBox}>
            <Text style={[styles.statVal, { color: COLORS.accentEmerald }]}>{completedCount}</Text>
            <Text style={styles.statLabel}>Selesai</Text>
          </View>
          <View style={styles.statBox}>
            <Text style={[styles.statVal, { color: COLORS.accentSky }]}>{inProgressCount}</Text>
            <Text style={styles.statLabel}>Berjalan</Text>
          </View>
          <View style={styles.statBox}>
            <Text style={[styles.statVal, { color: COLORS.accentAmber }]}>{todoCount}</Text>
            <Text style={styles.statLabel}>Belum Mulai</Text>
          </View>
        </View>

        {/* Add Module CTA */}
        <TouchableOpacity
          style={styles.addCtaBtn}
          onPress={() => setModalVisible(true)}
        >
          <Ionicons name="add" size={18} color="#ffffff" style={{ marginRight: 6 }} />
          <Text style={styles.addCtaText}>Tambah Target Modul Baru</Text>
        </TouchableOpacity>
      </View>

      {/* Filter Tabs */}
      <View style={styles.filterBar}>
        <TouchableOpacity
          style={[styles.filterBtn, filterStatus === 'ALL' && styles.filterBtnActive]}
          onPress={() => setFilterStatus('ALL')}
        >
          <Text style={[styles.filterText, filterStatus === 'ALL' && styles.filterTextActive]}>
            Semua ({totalCount})
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.filterBtn, filterStatus === 'IN_PROGRESS' && styles.filterBtnActiveSky]}
          onPress={() => setFilterStatus('IN_PROGRESS')}
        >
          <Text style={[styles.filterText, filterStatus === 'IN_PROGRESS' && styles.filterTextActive]}>
            Berjalan ({inProgressCount})
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.filterBtn, filterStatus === 'TO_DO' && styles.filterBtnActiveAmber]}
          onPress={() => setFilterStatus('TO_DO')}
        >
          <Text style={[styles.filterText, filterStatus === 'TO_DO' && styles.filterTextActive]}>
            To Do ({todoCount})
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.filterBtn, filterStatus === 'COMPLETED' && styles.filterBtnActiveEmerald]}
          onPress={() => setFilterStatus('COMPLETED')}
        >
          <Text style={[styles.filterText, filterStatus === 'COMPLETED' && styles.filterTextActive]}>
            Selesai ({completedCount})
          </Text>
        </TouchableOpacity>
      </View>

      {/* Module Cards List */}
      {loading ? (
        <View style={styles.loadingWrap}>
          <ActivityIndicator size="large" color={COLORS.primary} />
          <Text style={styles.loadingText}>Memuat rencana belajar...</Text>
        </View>
      ) : filteredItems.length === 0 ? (
        <View style={styles.emptyCard}>
          <Ionicons name="folder-open-outline" size={42} color={COLORS.textSub} />
          <Text style={styles.emptyTitle}>Belum Ada Modul</Text>
          <Text style={styles.emptyDesc}>
            Tambahkan modul keahlian dari tab Analisis atau klik tombol "+ Tambah Target Modul Baru" di atas.
          </Text>
        </View>
      ) : (
        <View style={styles.itemsList}>
          {filteredItems.map(item => {
            const isDone = item.status === 'Completed';
            const isInProg = item.status === 'In Progress';

            return (
              <View
                key={item.id}
                style={[
                  styles.itemCard,
                  isDone && styles.itemCardDone,
                  isInProg && styles.itemCardInProg
                ]}
              >
                {/* Item Top: Week & Actions */}
                <View style={styles.itemTopRow}>
                  <View style={styles.weekPill}>
                    <Ionicons name="calendar-outline" size={12} color="#4338ca" />
                    <Text style={styles.weekPillText}>Target: Minggu {item.target_week || 1}</Text>
                  </View>

                  <TouchableOpacity
                    style={styles.trashBtn}
                    onPress={() => handleDelete(item)}
                  >
                    <Ionicons name="trash-outline" size={16} color="#ef4444" />
                  </TouchableOpacity>
                </View>

                {/* Skill Title & ID */}
                <View style={styles.itemTitleRow}>
                  <Text style={styles.itemTitle}>{item.canonical_name}</Text>
                  <View style={styles.skillCodeBadge}>
                    <Text style={styles.skillCodeText}>{item.skill_id}</Text>
                  </View>
                </View>

                {/* Status Switcher (3 Buttons) */}
                <View style={styles.statusSwitcher}>
                  <TouchableOpacity
                    style={[
                      styles.statusSwitchBtn,
                      item.status === 'To Do' && styles.switchBtnToDo
                    ]}
                    onPress={() => handleStatusChange(item, 'To Do')}
                  >
                    <Ionicons
                      name="hourglass-outline"
                      size={12}
                      color={item.status === 'To Do' ? '#ffffff' : '#64748b'}
                      style={{ marginRight: 4 }}
                    />
                    <Text
                      style={[
                        styles.switchBtnText,
                        item.status === 'To Do' && styles.switchBtnTextActive
                      ]}
                    >
                      Belum Mulai
                    </Text>
                  </TouchableOpacity>

                  <TouchableOpacity
                    style={[
                      styles.statusSwitchBtn,
                      item.status === 'In Progress' && styles.switchBtnInProg
                    ]}
                    onPress={() => handleStatusChange(item, 'In Progress')}
                  >
                    <Ionicons
                      name="play-circle-outline"
                      size={12}
                      color={item.status === 'In Progress' ? '#ffffff' : '#64748b'}
                      style={{ marginRight: 4 }}
                    />
                    <Text
                      style={[
                        styles.switchBtnText,
                        item.status === 'In Progress' && styles.switchBtnTextActive
                      ]}
                    >
                      Berjalan
                    </Text>
                  </TouchableOpacity>

                  <TouchableOpacity
                    style={[
                      styles.statusSwitchBtn,
                      item.status === 'Completed' && styles.switchBtnDone
                    ]}
                    onPress={() => handleStatusChange(item, 'Completed')}
                  >
                    <Ionicons
                      name="checkmark-circle"
                      size={12}
                      color={item.status === 'Completed' ? '#ffffff' : '#64748b'}
                      style={{ marginRight: 4 }}
                    />
                    <Text
                      style={[
                        styles.switchBtnText,
                        item.status === 'Completed' && styles.switchBtnTextActive
                      ]}
                    >
                      Selesai
                    </Text>
                  </TouchableOpacity>
                </View>

                {/* External Documentation Link */}
                {item.resource_url && (
                  <TouchableOpacity
                    style={styles.docLinkRow}
                    onPress={() => handleOpenDoc(item.resource_url)}
                  >
                    <Ionicons name="book-outline" size={14} color={COLORS.primary} />
                    <Text style={styles.docLinkText} numberOfLines={1}>
                      {item.resource_title || 'Dokumentasi Resmi & Tutorial'}
                    </Text>
                    <Ionicons name="open-outline" size={13} color={COLORS.primary} />
                  </TouchableOpacity>
                )}
              </View>
            );
          })}
        </View>
      )}

      {/* Add Module Modal */}
      <Modal
        visible={modalVisible}
        transparent={true}
        animationType="slide"
        onRequestClose={() => setModalVisible(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Tambah Target Modul</Text>
              <TouchableOpacity onPress={() => setModalVisible(false)}>
                <Ionicons name="close" size={22} color={COLORS.textMain} />
              </TouchableOpacity>
            </View>

            <Text style={styles.modalInputLabel}>Pilih Keahlian Sasaran:</Text>
            <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chipScroll}>
              <View style={styles.chipRow}>
                {CANONICAL_ITEMS.map(skill => {
                  const isSelected = selectedSkillId === skill.id;
                  return (
                    <TouchableOpacity
                      key={skill.id}
                      style={[styles.modalChip, isSelected && styles.modalChipActive]}
                      onPress={() => setSelectedSkillId(skill.id)}
                    >
                      <Text style={[styles.modalChipText, isSelected && styles.modalChipTextActive]}>
                        {skill.name}
                      </Text>
                    </TouchableOpacity>
                  );
                })}
              </View>
            </ScrollView>

            <Text style={styles.modalInputLabel}>Target Minggu Belajar:</Text>
            <TextInput
              style={styles.modalTextInput}
              keyboardType="numeric"
              placeholder="Contoh: 1, 2, 3..."
              value={targetWeekInput}
              onChangeText={setTargetWeekInput}
            />

            <View style={styles.modalBtnRow}>
              <TouchableOpacity
                style={styles.modalCancelBtn}
                onPress={() => setModalVisible(false)}
              >
                <Text style={styles.modalCancelText}>Batal</Text>
              </TouchableOpacity>

              <TouchableOpacity
                style={styles.modalSubmitBtn}
                onPress={handleAddModule}
                disabled={submittingAdd}
              >
                {submittingAdd ? (
                  <ActivityIndicator size="small" color="#ffffff" />
                ) : (
                  <Text style={styles.modalSubmitText}>Simpan Modul</Text>
                )}
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </Modal>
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
  dashboardCard: {
    backgroundColor: '#ffffff',
    borderRadius: 18,
    padding: 18,
    borderWidth: 1,
    borderColor: '#e2e8f0',
    marginBottom: 16,
    shadowColor: '#0f172a',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.05,
    shadowRadius: 10,
    elevation: 3,
  },
  dashHeaderRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 14,
  },
  dashSub: {
    fontSize: 9,
    fontWeight: '800',
    color: '#6366f1',
    letterSpacing: 1,
  },
  dashTitle: {
    fontSize: 18,
    fontWeight: '800',
    color: COLORS.textMain,
    marginTop: 2,
  },
  progressCircleBadge: {
    backgroundColor: '#eef2ff',
    borderRadius: 12,
    paddingHorizontal: 12,
    paddingVertical: 8,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#c7d2fe',
  },
  progressCircleVal: {
    fontSize: 18,
    fontWeight: '900',
    color: COLORS.primary,
  },
  progressCircleSub: {
    fontSize: 8,
    fontWeight: '800',
    color: COLORS.textMuted,
  },
  progressBarTrack: {
    height: 8,
    backgroundColor: '#f1f5f9',
    borderRadius: 4,
    overflow: 'hidden',
    marginBottom: 14,
  },
  progressBarThumb: {
    height: '100%',
    backgroundColor: COLORS.accentEmerald,
    borderRadius: 4,
  },
  statsRow: {
    flexDirection: 'row',
    backgroundColor: '#f8fafc',
    borderRadius: 12,
    paddingVertical: 10,
    borderWidth: 1,
    borderColor: '#f1f5f9',
    marginBottom: 14,
  },
  statBox: {
    flex: 1,
    alignItems: 'center',
  },
  statVal: {
    fontSize: 16,
    fontWeight: '800',
    color: COLORS.textMain,
  },
  statLabel: {
    fontSize: 9,
    fontWeight: '600',
    color: COLORS.textSub,
    marginTop: 2,
  },
  addCtaBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: COLORS.primary,
    paddingVertical: 10,
    borderRadius: 10,
  },
  addCtaText: {
    color: '#ffffff',
    fontSize: 13,
    fontWeight: '700',
  },
  filterBar: {
    flexDirection: 'row',
    gap: 6,
    marginBottom: 16,
  },
  filterBtn: {
    flex: 1,
    paddingVertical: 7,
    borderRadius: 8,
    backgroundColor: '#ffffff',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  filterBtnActive: {
    backgroundColor: COLORS.primary,
    borderColor: COLORS.primary,
  },
  filterBtnActiveSky: {
    backgroundColor: COLORS.accentSky,
    borderColor: COLORS.accentSky,
  },
  filterBtnActiveAmber: {
    backgroundColor: COLORS.accentAmber,
    borderColor: COLORS.accentAmber,
  },
  filterBtnActiveEmerald: {
    backgroundColor: COLORS.accentEmerald,
    borderColor: COLORS.accentEmerald,
  },
  filterText: {
    fontSize: 10,
    fontWeight: '600',
    color: COLORS.textMuted,
  },
  filterTextActive: {
    color: '#ffffff',
    fontWeight: '700',
  },
  itemsList: {
    gap: 12,
  },
  itemCard: {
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
  itemCardDone: {
    borderLeftWidth: 4,
    borderLeftColor: COLORS.accentEmerald,
  },
  itemCardInProg: {
    borderLeftWidth: 4,
    borderLeftColor: COLORS.accentSky,
  },
  itemTopRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  weekPill: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#eef2ff',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    borderWidth: 1,
    borderColor: '#c7d2fe',
  },
  weekPillText: {
    fontSize: 10,
    fontWeight: '700',
    color: '#4338ca',
    marginLeft: 4,
  },
  trashBtn: {
    padding: 4,
  },
  itemTitleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 12,
  },
  itemTitle: {
    fontSize: 16,
    fontWeight: '800',
    color: COLORS.textMain,
  },
  skillCodeBadge: {
    backgroundColor: '#f1f5f9',
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 4,
  },
  skillCodeText: {
    fontSize: 10,
    fontWeight: '700',
    color: '#64748b',
  },
  statusSwitcher: {
    flexDirection: 'row',
    backgroundColor: '#f8fafc',
    borderRadius: 8,
    padding: 3,
    gap: 4,
    marginBottom: 10,
    borderWidth: 1,
    borderColor: '#f1f5f9',
  },
  statusSwitchBtn: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 6,
    borderRadius: 6,
  },
  switchBtnToDo: {
    backgroundColor: COLORS.accentAmber,
  },
  switchBtnInProg: {
    backgroundColor: COLORS.accentSky,
  },
  switchBtnDone: {
    backgroundColor: COLORS.accentEmerald,
  },
  switchBtnText: {
    fontSize: 10,
    fontWeight: '600',
    color: '#64748b',
  },
  switchBtnTextActive: {
    color: '#ffffff',
    fontWeight: '700',
  },
  docLinkRow: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f8fafc',
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  docLinkText: {
    flex: 1,
    fontSize: 11,
    fontWeight: '600',
    color: COLORS.primary,
    marginLeft: 6,
    marginRight: 6,
  },
  loadingWrap: {
    paddingVertical: 40,
    alignItems: 'center',
  },
  loadingText: {
    fontSize: 12,
    color: COLORS.textMuted,
    marginTop: 8,
  },
  emptyCard: {
    backgroundColor: '#ffffff',
    borderRadius: 16,
    padding: 32,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  emptyTitle: {
    fontSize: 15,
    fontWeight: '800',
    color: COLORS.textMain,
    marginTop: 10,
  },
  emptyDesc: {
    fontSize: 12,
    color: COLORS.textMuted,
    textAlign: 'center',
    marginTop: 6,
    lineHeight: 18,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'center',
    padding: 20,
  },
  modalContent: {
    backgroundColor: '#ffffff',
    borderRadius: 18,
    padding: 20,
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  modalTitle: {
    fontSize: 16,
    fontWeight: '800',
    color: COLORS.textMain,
  },
  modalInputLabel: {
    fontSize: 11,
    fontWeight: '700',
    color: COLORS.textMuted,
    textTransform: 'uppercase',
    marginBottom: 8,
  },
  chipScroll: {
    marginBottom: 14,
  },
  chipRow: {
    flexDirection: 'row',
    gap: 8,
  },
  modalChip: {
    backgroundColor: '#f1f5f9',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  modalChipActive: {
    backgroundColor: COLORS.primary,
    borderColor: COLORS.primary,
  },
  modalChipText: {
    fontSize: 12,
    fontWeight: '600',
    color: COLORS.textMain,
  },
  modalChipTextActive: {
    color: '#ffffff',
    fontWeight: '700',
  },
  modalTextInput: {
    backgroundColor: '#f8fafc',
    borderWidth: 1,
    borderColor: '#e2e8f0',
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 14,
    color: COLORS.textMain,
    marginBottom: 18,
  },
  modalBtnRow: {
    flexDirection: 'row',
    gap: 10,
  },
  modalCancelBtn: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 10,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  modalCancelText: {
    fontSize: 13,
    fontWeight: '600',
    color: COLORS.textMuted,
  },
  modalSubmitBtn: {
    flex: 1,
    backgroundColor: COLORS.primary,
    paddingVertical: 10,
    borderRadius: 10,
    alignItems: 'center',
  },
  modalSubmitText: {
    fontSize: 13,
    fontWeight: '700',
    color: '#ffffff',
  },
});
