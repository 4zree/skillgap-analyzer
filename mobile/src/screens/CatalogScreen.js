import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  ActivityIndicator
} from 'react-native';
import { Ionicons, FontAwesome5, MaterialCommunityIcons } from '@expo/vector-icons';
import { COLORS, CATEGORY_COLORS } from '../constants/theme';
import { fetchJobRole } from '../services/api';

const CANONICAL_DETAILS = {
  'Python': {
    code: 'SKL-01',
    category: 'Programming Language',
    weight: 2,
    importance: 'Mandatory',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'Bahasa pemrograman inti backend, sintaks modern, penanganan exception, data structures (dict, list, set), dan async programming.',
    topics: ['OOP Python', 'List Comprehensions', 'Type Hinting', 'Asyncio']
  },
  'FastAPI': {
    code: 'SKL-02',
    category: 'Web Framework',
    weight: 2,
    importance: 'Mandatory',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'Framework ASGI modern performa tinggi untuk membangun REST API dengan Python 3.8+ berbasis standard type hints & Pydantic.',
    topics: ['Path & Query Parameters', 'Pydantic Schemas', 'Dependency Injection', 'OAuth2 & JWT']
  },
  'PostgreSQL': {
    code: 'SKL-03',
    category: 'Relational Database',
    weight: 2,
    importance: 'Mandatory',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'Database relasional ACID utama. Perancangan skema relasional, normalisasi 3NF, foreign keys, indeks, dan transaksi.',
    topics: ['Schema Design (3NF)', 'Indexing & Explain', 'Foreign Keys & Constraints', 'ACID Transactions']
  },
  'RESTful API': {
    code: 'SKL-04',
    category: 'API Architecture',
    weight: 2,
    importance: 'Mandatory',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'Prinsip arsitektur HTTP API, status codes (2xx, 4xx, 5xx), representasi stateless, CRUD endpoints, dan pagination.',
    topics: ['HTTP Methods & Statuses', 'REST Constraints', 'Payload Validation', 'Pagination & Filtering']
  },
  'Git': {
    code: 'SKL-05',
    category: 'Version Control',
    weight: 2,
    importance: 'Mandatory',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'Sistem kontrol versi terdistribusi untuk kolaborasi tim, branching strategy (Git Flow), pull requests, dan merge conflict handling.',
    topics: ['Branching & Merging', 'Git Rebase & Reset', 'Pull Requests & Review', 'Conventional Commits']
  },
  'SQL': {
    code: 'SKL-06',
    category: 'Relational Database',
    weight: 2,
    importance: 'Mandatory',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'Bahasa query terstruktur untuk manipulasi data relasional, complex JOINs, agregasi (GROUP BY, HAVING), subqueries.',
    topics: ['INNER/LEFT/RIGHT JOIN', 'GROUP BY & Aggregations', 'Subqueries', 'CRUD Operations']
  },
  'JWT': {
    code: 'SKL-07',
    category: 'Security',
    weight: 2,
    importance: 'Mandatory',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'JSON Web Token untuk otentikasi stateless, pembuatan token berbasis payload rahasia, claims, expiry, dan validasi middleware.',
    topics: ['Header, Payload & Signature', 'Access & Refresh Tokens', 'Password Hashing (Bcrypt)', 'Bearer Auth Middleware']
  },
  'Docker': {
    code: 'SKL-08',
    category: 'DevOps',
    weight: 2,
    importance: 'Mandatory',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'Kompilasi container aplikasi backend dan database service (Postgres/Redis) menggunakan Dockerfile dan Docker Compose terisolasi.',
    topics: ['Dockerfile Optimization', 'Multi-stage Builds', 'Docker Compose', 'Volumes & Networks']
  },
  'Redis': {
    code: 'SKL-09',
    category: 'Caching',
    weight: 1,
    importance: 'Preferred',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'In-memory key-value data store untuk cache respons database, rate limiting, pub/sub, dan session management.',
    topics: ['Key-Value Operations', 'TTL & Expiry', 'Cache Invalidation Strategy', 'Rate Limiting']
  },
  'Unit Testing': {
    code: 'SKL-10',
    category: 'Testing',
    weight: 1,
    importance: 'Preferred',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'Pengujian otomatis unit fungsi dan endpoints API menggunakan pytest, fixtures, mocking, dan target code coverage > 80%.',
    topics: ['pytest Framework', 'TestClient FastAPI', 'Fixtures & Mocking', 'Assertive Edge Cases']
  },
  'Clean Architecture': {
    code: 'SKL-11',
    category: 'Architecture',
    weight: 1,
    importance: 'Preferred',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'Pemisahan tanggung jawab sistem menjadi Controller/Router, Business Service, Repository/DAO, dan Domain Entities yang modular.',
    topics: ['Layer Separation', 'Dependency Inversion', 'Repository Pattern', 'Decoupled Business Logic']
  },
  'CI/CD': {
    code: 'SKL-12',
    category: 'DevOps',
    weight: 1,
    importance: 'Preferred',
    minLevel: 'Level 2 (Terbimbing)',
    desc: 'Automasi pipeline Continuous Integration & Deployment (GitHub Actions) untuk linting, testing otomatis, dan verifikasi build.',
    topics: ['GitHub Actions Workflows', 'Automated Testing Pipeline', 'Linting & Formatting Check', 'Artifact Delivery']
  }
};

export default function CatalogScreen() {
  const [role, setRole] = useState(null);
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedFilter, setSelectedFilter] = useState('ALL'); // ALL, MANDATORY, PREFERRED

  useEffect(() => {
    loadRoleData();
  }, []);

  async function loadRoleData() {
    setLoading(true);
    try {
      const data = await fetchJobRole(1);
      setRole(data);
    } catch (e) {
      console.warn("Failed to load role catalog:", e);
    } finally {
      setLoading(false);
    }
  }

  const allSkills = Object.keys(CANONICAL_DETAILS).map(name => ({
    name,
    ...CANONICAL_DETAILS[name]
  }));

  const filteredSkills = allSkills.filter(item => {
    // Filter by type
    if (selectedFilter === 'MANDATORY' && item.importance !== 'Mandatory') return false;
    if (selectedFilter === 'PREFERRED' && item.importance !== 'Preferred') return false;

    // Filter by search
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      const matchName = item.name.toLowerCase().includes(q);
      const matchCat = item.category.toLowerCase().includes(q);
      const matchDesc = item.desc.toLowerCase().includes(q);
      return matchName || matchCat || matchDesc;
    }
    return true;
  });

  const mandatoryCount = allSkills.filter(s => s.importance === 'Mandatory').length;
  const preferredCount = allSkills.filter(s => s.importance === 'Preferred').length;

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Header Benchmark Role Card */}
      <View style={styles.roleHeaderCard}>
        <View style={styles.badgeRow}>
          <View style={styles.benchmarkPill}>
            <Ionicons name="ribbon" size={13} color="#4f46e5" />
            <Text style={styles.benchmarkPillText}>STANDAR ACUAN JABATAN</Text>
          </View>
          <View style={styles.kappaPill}>
            <Text style={styles.kappaText}>κ = 0.9887 (Validasi Pakar)</Text>
          </View>
        </View>

        <Text style={styles.roleTitle}>Junior Backend Developer</Text>
        <Text style={styles.roleDesc}>
          Merancang, membangun, dan memelihara arsitektur REST API berkinerja tinggi,
          relasional database, integrasi layanan mikro, dan keamanan data.
        </Text>

        {/* Stats Row */}
        <View style={styles.statGrid}>
          <View style={styles.statItem}>
            <Text style={styles.statVal}>12</Text>
            <Text style={styles.statLabel}>Keahlian Kanonikal</Text>
          </View>
          <View style={styles.statDivider} />
          <View style={styles.statItem}>
            <Text style={styles.statVal}>20</Text>
            <Text style={styles.statLabel}>Total Poin Acuan</Text>
          </View>
          <View style={styles.statDivider} />
          <View style={styles.statItem}>
            <Text style={[styles.statVal, { color: COLORS.accentRose }]}>8</Text>
            <Text style={styles.statLabel}>Wajib (w = 2)</Text>
          </View>
          <View style={styles.statDivider} />
          <View style={styles.statItem}>
            <Text style={[styles.statVal, { color: COLORS.accentAmber }]}>4</Text>
            <Text style={styles.statLabel}>Pilihan (w = 1)</Text>
          </View>
        </View>
      </View>

      {/* Formula Explanation Callout */}
      <View style={styles.formulaCallout}>
        <View style={styles.formulaHeader}>
          <Ionicons name="calculator-outline" size={16} color="#6366f1" />
          <Text style={styles.formulaTitle}>Skema Pembobotan Tertimbang</Text>
        </View>
        <Text style={styles.formulaText}>
          Skor dihitung melalui rasio bobot:
          {'\n'}
          <Text style={styles.formulaCode}>Coverage = (Σ w_i × match_i) / 20 × 100%</Text>
          {'\n'}
          Keahlian <Text style={{ fontWeight: '700', color: COLORS.accentRose }}>Mandatory bernilai 2 poin</Text> karena merupakan prasyarat mutlak operasional backend.
        </Text>
      </View>

      {/* Search & Filter Section */}
      <View style={styles.filterSection}>
        <View style={styles.searchBar}>
          <Ionicons name="search" size={17} color={COLORS.textSub} style={{ marginRight: 8 }} />
          <TextInput
            style={styles.searchInput}
            placeholder="Cari keahlian acuan, kategori, topik..."
            placeholderTextColor={COLORS.textSub}
            value={searchQuery}
            onChangeText={setSearchQuery}
          />
          {searchQuery.length > 0 && (
            <TouchableOpacity onPress={() => setSearchQuery('')}>
              <Ionicons name="close-circle" size={17} color={COLORS.textSub} />
            </TouchableOpacity>
          )}
        </View>

        {/* Filter Pills */}
        <View style={styles.pillsRow}>
          <TouchableOpacity
            style={[styles.filterPill, selectedFilter === 'ALL' && styles.filterPillActive]}
            onPress={() => setSelectedFilter('ALL')}
          >
            <Text style={[styles.filterPillText, selectedFilter === 'ALL' && styles.filterPillTextActive]}>
              Semua ({allSkills.length})
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.filterPill, selectedFilter === 'MANDATORY' && styles.filterPillMandatoryActive]}
            onPress={() => setSelectedFilter('MANDATORY')}
          >
            <Ionicons name="alert-circle" size={12} color={selectedFilter === 'MANDATORY' ? '#fff' : COLORS.accentRose} />
            <Text style={[styles.filterPillText, selectedFilter === 'MANDATORY' && styles.filterPillTextActive]}>
              Mandatory (w=2) • {mandatoryCount}
            </Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.filterPill, selectedFilter === 'PREFERRED' && styles.filterPillPreferredActive]}
            onPress={() => setSelectedFilter('PREFERRED')}
          >
            <Ionicons name="star" size={12} color={selectedFilter === 'PREFERRED' ? '#fff' : COLORS.accentAmber} />
            <Text style={[styles.filterPillText, selectedFilter === 'PREFERRED' && styles.filterPillTextActive]}>
              Preferred (w=1) • {preferredCount}
            </Text>
          </TouchableOpacity>
        </View>
      </View>

      {/* Catalog List */}
      <View style={styles.listContainer}>
        {filteredSkills.map((skill, index) => {
          const isMandatory = skill.importance === 'Mandatory';
          const catColor = CATEGORY_COLORS[skill.category] || { bg: '#f1f5f9', text: '#334155', border: '#cbd5e1' };

          return (
            <View key={skill.code} style={styles.card}>
              {/* Card Header */}
              <View style={styles.cardTopRow}>
                <View style={styles.cardTitleBlock}>
                  <View style={styles.codeBadge}>
                    <Text style={styles.codeText}>{skill.code}</Text>
                  </View>
                  <Text style={styles.cardTitle}>{skill.name}</Text>
                </View>

                {/* Importance Badge */}
                <View style={[styles.importanceBadge, isMandatory ? styles.mandatoryBadge : styles.preferredBadge]}>
                  <Ionicons
                    name={isMandatory ? 'flame' : 'sparkles'}
                    size={11}
                    color={isMandatory ? '#b91c1c' : '#b45309'}
                    style={{ marginRight: 3 }}
                  />
                  <Text style={[styles.importanceText, isMandatory ? styles.mandatoryText : styles.preferredText]}>
                    {isMandatory ? 'Wajib (w=2)' : 'Pilihan (w=1)'}
                  </Text>
                </View>
              </View>

              {/* Category & Expected Level Bar */}
              <View style={styles.metaRow}>
                <View style={[styles.categoryPill, { backgroundColor: catColor.bg, borderColor: catColor.border }]}>
                  <Text style={[styles.categoryText, { color: catColor.text }]}>{skill.category}</Text>
                </View>

                <View style={styles.levelTargetPill}>
                  <Ionicons name="school-outline" size={12} color={COLORS.primary} style={{ marginRight: 4 }} />
                  <Text style={styles.levelTargetText}>Standar: {skill.minLevel}</Text>
                </View>
              </View>

              {/* Description */}
              <Text style={styles.cardDesc}>{skill.desc}</Text>

              {/* Recommended Subtopics */}
              <View style={styles.topicsContainer}>
                <Text style={styles.topicsLabel}>Cakupan Kompetensi:</Text>
                <View style={styles.topicChips}>
                  {skill.topics.map((t, idx) => (
                    <View key={idx} style={styles.topicChip}>
                      <Text style={styles.topicChipText}>{t}</Text>
                    </View>
                  ))}
                </View>
              </View>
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
  roleHeaderCard: {
    backgroundColor: '#ffffff',
    borderRadius: 18,
    padding: 18,
    borderWidth: 1,
    borderColor: '#e2e8f0',
    shadowColor: '#0f172a',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.05,
    shadowRadius: 10,
    elevation: 3,
    marginBottom: 16,
  },
  badgeRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  benchmarkPill: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#eef2ff',
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#c7d2fe',
  },
  benchmarkPillText: {
    fontSize: 10,
    fontWeight: '800',
    color: '#4338ca',
    marginLeft: 4,
    letterSpacing: 0.5,
  },
  kappaPill: {
    backgroundColor: '#ecfdf5',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    borderWidth: 1,
    borderColor: '#a7f3d0',
  },
  kappaText: {
    fontSize: 10,
    fontWeight: '700',
    color: '#065f46',
  },
  roleTitle: {
    fontSize: 20,
    fontWeight: '800',
    color: COLORS.textMain,
    marginBottom: 6,
  },
  roleDesc: {
    fontSize: 13,
    color: COLORS.textMuted,
    lineHeight: 18,
    marginBottom: 16,
  },
  statGrid: {
    flexDirection: 'row',
    backgroundColor: '#f8fafc',
    borderRadius: 12,
    paddingVertical: 12,
    paddingHorizontal: 6,
    borderWidth: 1,
    borderColor: '#f1f5f9',
    alignItems: 'center',
  },
  statItem: {
    flex: 1,
    alignItems: 'center',
  },
  statVal: {
    fontSize: 18,
    fontWeight: '800',
    color: COLORS.primary,
  },
  statLabel: {
    fontSize: 9,
    fontWeight: '600',
    color: COLORS.textSub,
    marginTop: 2,
    textAlign: 'center',
  },
  statDivider: {
    width: 1,
    height: 24,
    backgroundColor: '#e2e8f0',
  },
  formulaCallout: {
    backgroundColor: '#f5f3ff',
    borderRadius: 14,
    padding: 14,
    borderWidth: 1,
    borderColor: '#ddd6fe',
    marginBottom: 16,
  },
  formulaHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 6,
  },
  formulaTitle: {
    fontSize: 12,
    fontWeight: '700',
    color: '#5b21b6',
    marginLeft: 6,
  },
  formulaText: {
    fontSize: 12,
    color: '#4c1d95',
    lineHeight: 18,
  },
  formulaCode: {
    fontFamily: 'monospace',
    fontWeight: '700',
    color: '#6d28d9',
    backgroundColor: '#ede9fe',
  },
  filterSection: {
    marginBottom: 16,
  },
  searchBar: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#ffffff',
    borderRadius: 12,
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderWidth: 1,
    borderColor: '#e2e8f0',
    marginBottom: 10,
  },
  searchInput: {
    flex: 1,
    fontSize: 13,
    color: COLORS.textMain,
  },
  pillsRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  filterPill: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#ffffff',
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  filterPillActive: {
    backgroundColor: COLORS.primary,
    borderColor: COLORS.primary,
  },
  filterPillMandatoryActive: {
    backgroundColor: COLORS.accentRose,
    borderColor: COLORS.accentRose,
  },
  filterPillPreferredActive: {
    backgroundColor: COLORS.accentAmber,
    borderColor: COLORS.accentAmber,
  },
  filterPillText: {
    fontSize: 11,
    fontWeight: '600',
    color: COLORS.textMuted,
    marginLeft: 4,
  },
  filterPillTextActive: {
    color: '#ffffff',
    fontWeight: '700',
  },
  listContainer: {
    gap: 12,
  },
  card: {
    backgroundColor: '#ffffff',
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
    borderColor: '#e2e8f0',
    shadowColor: '#0f172a',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.04,
    shadowRadius: 6,
    elevation: 2,
  },
  cardTopRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  cardTitleBlock: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  codeBadge: {
    backgroundColor: '#f1f5f9',
    paddingHorizontal: 6,
    paddingVertical: 3,
    borderRadius: 6,
    marginRight: 8,
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  codeText: {
    fontSize: 10,
    fontWeight: '800',
    color: '#475569',
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: '800',
    color: COLORS.textMain,
  },
  importanceBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    borderWidth: 1,
  },
  mandatoryBadge: {
    backgroundColor: '#fef2f2',
    borderColor: '#fecaca',
  },
  preferredBadge: {
    backgroundColor: '#fffbeb',
    borderColor: '#fde68a',
  },
  importanceText: {
    fontSize: 10,
    fontWeight: '700',
  },
  mandatoryText: {
    color: '#b91c1c',
  },
  preferredText: {
    color: '#b45309',
  },
  metaRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginBottom: 10,
  },
  categoryPill: {
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 6,
    borderWidth: 1,
  },
  categoryText: {
    fontSize: 10,
    fontWeight: '700',
  },
  levelTargetPill: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f0fdf4',
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 6,
    borderWidth: 1,
    borderColor: '#bbf7d0',
  },
  levelTargetText: {
    fontSize: 10,
    fontWeight: '600',
    color: '#166534',
  },
  cardDesc: {
    fontSize: 12,
    color: COLORS.textMuted,
    lineHeight: 18,
    marginBottom: 12,
  },
  topicsContainer: {
    backgroundColor: '#f8fafc',
    borderRadius: 10,
    padding: 10,
    borderWidth: 1,
    borderColor: '#f1f5f9',
  },
  topicsLabel: {
    fontSize: 10,
    fontWeight: '700',
    color: COLORS.textSub,
    marginBottom: 6,
    textTransform: 'uppercase',
  },
  topicChips: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 6,
  },
  topicChip: {
    backgroundColor: '#ffffff',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 6,
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  topicChipText: {
    fontSize: 10,
    fontWeight: '600',
    color: '#334155',
  },
});
