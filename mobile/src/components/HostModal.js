import React, { useState } from 'react';
import {
  View,
  Text,
  Modal,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  Alert
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS } from '../constants/theme';
import { setApiHost, getApiBase } from '../services/api';

export default function HostModal({ visible, onClose, onHostChanged }) {
  const current = getApiBase().replace(/^https?:\/\//, '').replace(/\/api$/, '');
  const [hostInput, setHostInput] = useState(current);

  const presets = [
    { label: 'Wi-Fi Laptop (HP Fisik)', host: '10.234.144.252:8000' },
    { label: 'Android Emulator', host: '10.0.2.2:8000' },
    { label: 'Localhost / Web', host: 'localhost:8000' }
  ];

  function handleSave(hostToSet) {
    const target = hostToSet || hostInput;
    if (!target.trim()) {
      Alert.alert("Input Kosong", "Masukkan alamat IP server FastAPI.");
      return;
    }
    setApiHost(target.trim());
    if (onHostChanged) onHostChanged(target.trim());
    onClose();
  }

  return (
    <Modal visible={visible} transparent={true} animationType="fade" onRequestClose={onClose}>
      <View style={styles.overlay}>
        <View style={styles.card}>
          <View style={styles.header}>
            <View style={styles.headerTitleRow}>
              <Ionicons name="server" size={18} color={COLORS.primary} style={{ marginRight: 6 }} />
              <Text style={styles.title}>Pengaturan Server API</Text>
            </View>
            <TouchableOpacity onPress={onClose}>
              <Ionicons name="close" size={20} color={COLORS.textMuted} />
            </TouchableOpacity>
          </View>

          <Text style={styles.desc}>
            Agar aplikasi Expo Go di smartphone Anda dapat berkomunikasi dengan backend FastAPI, pastikan smartphone dan laptop terhubung ke jaringan Wi-Fi yang sama.
          </Text>

          <Text style={styles.inputLabel}>Alamat IP & Port Backend:</Text>
          <TextInput
            style={styles.textInput}
            value={hostInput}
            onChangeText={setHostInput}
            placeholder="10.234.144.252:8000"
            autoCapitalize="none"
            autoCorrect={false}
          />

          <Text style={styles.presetLabel}>Preset Cepat:</Text>
          <View style={styles.presetList}>
            {presets.map((p, idx) => (
              <TouchableOpacity
                key={idx}
                style={styles.presetBtn}
                onPress={() => {
                  setHostInput(p.host);
                  handleSave(p.host);
                }}
              >
                <Text style={styles.presetBtnLabel}>{p.label}</Text>
                <Text style={styles.presetBtnHost}>{p.host}</Text>
              </TouchableOpacity>
            ))}
          </View>

          <View style={styles.btnRow}>
            <TouchableOpacity style={styles.cancelBtn} onPress={onClose}>
              <Text style={styles.cancelText}>Tutup</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.saveBtn} onPress={() => handleSave(hostInput)}>
              <Text style={styles.saveText}>Terapkan</Text>
            </TouchableOpacity>
          </View>
        </View>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  overlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'center',
    padding: 20,
  },
  card: {
    backgroundColor: '#ffffff',
    borderRadius: 18,
    padding: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.1,
    shadowRadius: 10,
    elevation: 4,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 10,
  },
  headerTitleRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  title: {
    fontSize: 16,
    fontWeight: '800',
    color: COLORS.textMain,
  },
  desc: {
    fontSize: 12,
    color: COLORS.textMuted,
    lineHeight: 18,
    marginBottom: 14,
  },
  inputLabel: {
    fontSize: 11,
    fontWeight: '700',
    color: COLORS.textSub,
    textTransform: 'uppercase',
    marginBottom: 6,
  },
  textInput: {
    backgroundColor: '#f8fafc',
    borderWidth: 1,
    borderColor: '#e2e8f0',
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 14,
    color: COLORS.textMain,
    marginBottom: 14,
    fontFamily: 'monospace',
  },
  presetLabel: {
    fontSize: 11,
    fontWeight: '700',
    color: COLORS.textSub,
    textTransform: 'uppercase',
    marginBottom: 6,
  },
  presetList: {
    gap: 6,
    marginBottom: 18,
  },
  presetBtn: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: '#f1f5f9',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 8,
  },
  presetBtnLabel: {
    fontSize: 11,
    fontWeight: '700',
    color: '#334155',
  },
  presetBtnHost: {
    fontSize: 11,
    fontWeight: '600',
    color: COLORS.primary,
    fontFamily: 'monospace',
  },
  btnRow: {
    flexDirection: 'row',
    gap: 10,
  },
  cancelBtn: {
    flex: 1,
    paddingVertical: 10,
    borderRadius: 10,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  cancelText: {
    fontSize: 13,
    fontWeight: '600',
    color: COLORS.textMuted,
  },
  saveBtn: {
    flex: 1,
    backgroundColor: COLORS.primary,
    paddingVertical: 10,
    borderRadius: 10,
    alignItems: 'center',
  },
  saveText: {
    fontSize: 13,
    fontWeight: '700',
    color: '#ffffff',
  },
});
