import React, { useState, Component } from 'react';
import {
  SafeAreaView,
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  StatusBar,
  Platform,
  ScrollView
} from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { COLORS } from './src/constants/theme';
import Header from './src/components/Header';
import HostModal from './src/components/HostModal';
import ProfileScreen from './src/screens/ProfileScreen';
import CatalogScreen from './src/screens/CatalogScreen';
import AnalysisScreen from './src/screens/AnalysisScreen';
import RoadmapScreen from './src/screens/RoadmapScreen';

// In-App Error Boundary to prevent Expo Go blue crash screen
class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    this.setState({ errorInfo });
    console.error("ErrorBoundary caught an error:", error, errorInfo);
  }

  handleRestart = () => {
    this.setState({ hasError: false, error: null, errorInfo: null });
  };

  render() {
    if (this.state.hasError) {
      return (
        <SafeAreaView style={styles.errorContainer}>
          <StatusBar barStyle="dark-content" backgroundColor="#ffffff" />
          <View style={styles.errorCard}>
            <Ionicons name="warning" size={48} color={COLORS.accentRose} />
            <Text style={styles.errorTitle}>Terjadi Kendala Tampilan</Text>
            <Text style={styles.errorDesc}>
              {this.state.error ? this.state.error.toString() : "Kesalahan internal komponen render."}
            </Text>
            <TouchableOpacity style={styles.restartBtn} onPress={this.handleRestart}>
              <Ionicons name="refresh" size={16} color="#ffffff" style={{ marginRight: 6 }} />
              <Text style={styles.restartBtnText}>Muat Ulang Aplikasi</Text>
            </TouchableOpacity>
          </View>
        </SafeAreaView>
      );
    }
    return this.props.children;
  }
}

export default function App() {
  const [activeTab, setActiveTab] = useState('PROFILE'); // PROFILE, CATALOG, ANALYSIS, ROADMAP
  const [hostModalOpen, setHostModalOpen] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  function triggerRefresh() {
    setRefreshKey(prev => prev + 1);
  }

  return (
    <SafeAreaProvider>
      <ErrorBoundary>
        <SafeAreaView style={styles.safeArea}>
          <StatusBar barStyle="dark-content" backgroundColor="#ffffff" />

          {/* Global App Header */}
          <Header onOpenHostModal={() => setHostModalOpen(true)} />

          {/* Active Screen View */}
          <View style={styles.screenContainer}>
            {activeTab === 'PROFILE' && (
              <ProfileScreen
                key={`profile-${refreshKey}`}
                onSkillUpdated={triggerRefresh}
                onNavigateAnalysis={() => setActiveTab('ANALYSIS')}
              />
            )}

            {activeTab === 'CATALOG' && (
              <CatalogScreen
                key={`catalog-${refreshKey}`}
              />
            )}

            {activeTab === 'ANALYSIS' && (
              <AnalysisScreen
                key={`analysis-${refreshKey}`}
                onNavigateRoadmap={() => setActiveTab('ROADMAP')}
              />
            )}

            {activeTab === 'ROADMAP' && (
              <RoadmapScreen
                key={`roadmap-${refreshKey}`}
              />
            )}
          </View>

          {/* Custom Bottom Tab Navigation Bar */}
          <View style={styles.tabBar}>
            {/* Tab 1: Profil */}
            <TouchableOpacity
              style={styles.tabItem}
              onPress={() => setActiveTab('PROFILE')}
              activeOpacity={0.7}
            >
              <View style={[styles.tabIconWrap, activeTab === 'PROFILE' && styles.tabIconActiveWrap]}>
                <Ionicons
                  name={activeTab === 'PROFILE' ? 'person' : 'person-outline'}
                  size={20}
                  color={activeTab === 'PROFILE' ? COLORS.primary : COLORS.textSub}
                />
              </View>
              <Text style={[styles.tabLabel, activeTab === 'PROFILE' && styles.tabLabelActive]}>
                Profil
              </Text>
            </TouchableOpacity>

            {/* Tab 2: Acuan */}
            <TouchableOpacity
              style={styles.tabItem}
              onPress={() => setActiveTab('CATALOG')}
              activeOpacity={0.7}
            >
              <View style={[styles.tabIconWrap, activeTab === 'CATALOG' && styles.tabIconActiveWrap]}>
                <Ionicons
                  name={activeTab === 'CATALOG' ? 'book' : 'book-outline'}
                  size={20}
                  color={activeTab === 'CATALOG' ? COLORS.primary : COLORS.textSub}
                />
              </View>
              <Text style={[styles.tabLabel, activeTab === 'CATALOG' && styles.tabLabelActive]}>
                Acuan
              </Text>
            </TouchableOpacity>

            {/* Tab 3: Analisis */}
            <TouchableOpacity
              style={styles.tabItem}
              onPress={() => setActiveTab('ANALYSIS')}
              activeOpacity={0.7}
            >
              <View style={[styles.tabIconWrap, activeTab === 'ANALYSIS' && styles.tabIconActiveWrap]}>
                <Ionicons
                  name={activeTab === 'ANALYSIS' ? 'analytics' : 'analytics-outline'}
                  size={20}
                  color={activeTab === 'ANALYSIS' ? COLORS.primary : COLORS.textSub}
                />
              </View>
              <Text style={[styles.tabLabel, activeTab === 'ANALYSIS' && styles.tabLabelActive]}>
                Analisis
              </Text>
            </TouchableOpacity>

            {/* Tab 4: Roadmap */}
            <TouchableOpacity
              style={styles.tabItem}
              onPress={() => setActiveTab('ROADMAP')}
              activeOpacity={0.7}
            >
              <View style={[styles.tabIconWrap, activeTab === 'ROADMAP' && styles.tabIconActiveWrap]}>
                <Ionicons
                  name={activeTab === 'ROADMAP' ? 'map' : 'map-outline'}
                  size={20}
                  color={activeTab === 'ROADMAP' ? COLORS.primary : COLORS.textSub}
                />
              </View>
              <Text style={[styles.tabLabel, activeTab === 'ROADMAP' && styles.tabLabelActive]}>
                Roadmap
              </Text>
            </TouchableOpacity>
          </View>

          {/* Host Configuration Modal */}
          <HostModal
            visible={hostModalOpen}
            onClose={() => setHostModalOpen(false)}
            onHostChanged={() => triggerRefresh()}
          />
        </SafeAreaView>
      </ErrorBoundary>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
    backgroundColor: '#ffffff',
  },
  screenContainer: {
    flex: 1,
    backgroundColor: COLORS.bg,
  },
  tabBar: {
    flexDirection: 'row',
    backgroundColor: '#ffffff',
    borderTopWidth: 1,
    borderTopColor: '#e2e8f0',
    paddingVertical: 8,
    paddingBottom: Platform.OS === 'ios' ? 20 : 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: -2 },
    shadowOpacity: 0.05,
    shadowRadius: 6,
    elevation: 8,
  },
  tabItem: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
  },
  tabIconWrap: {
    width: 36,
    height: 32,
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: 16,
    marginBottom: 2,
  },
  tabIconActiveWrap: {
    backgroundColor: '#eef2ff',
  },
  tabLabel: {
    fontSize: 10,
    fontWeight: '600',
    color: COLORS.textSub,
  },
  tabLabelActive: {
    color: COLORS.primary,
    fontWeight: '800',
  },
  errorContainer: {
    flex: 1,
    backgroundColor: '#f8fafc',
    justifyContent: 'center',
    alignItems: 'center',
    padding: 24,
  },
  errorCard: {
    backgroundColor: '#ffffff',
    borderRadius: 20,
    padding: 24,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#e2e8f0',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.08,
    shadowRadius: 10,
    elevation: 4,
    maxWidth: 360,
    width: '100%',
  },
  errorTitle: {
    fontSize: 18,
    fontWeight: '800',
    color: COLORS.textMain,
    marginTop: 12,
    marginBottom: 8,
  },
  errorDesc: {
    fontSize: 12,
    color: COLORS.textMuted,
    textAlign: 'center',
    lineHeight: 18,
    marginBottom: 20,
  },
  restartBtn: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: COLORS.primary,
    paddingVertical: 12,
    paddingHorizontal: 20,
    borderRadius: 12,
  },
  restartBtnText: {
    color: '#ffffff',
    fontSize: 13,
    fontWeight: '700',
  },
});
