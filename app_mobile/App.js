import React, { useState } from 'react';
import { ActivityIndicator, Platform, Pressable, ScrollView, StyleSheet, Switch, Text, TextInput, View } from 'react-native';

import { verifier } from './service.mjs';

const api = process.env.EXPO_PUBLIC_API_URL ||
  (Platform.OS === 'android' ? 'http://10.0.2.2:8000' : 'http://127.0.0.1:8000');
const fields = [
  ['montant', 'Montant (MAD)'],
  ['anciennete', 'Ancienneté (mois)'],
  ['freq_24h', 'Opérations en 24 h'],
];

export default function App() {
  const [values, setValues] = useState({ montant: '1800', anciennete: '30', freq_24h: '4' });
  const [night, setNight] = useState(true);
  const [key, setKey] = useState('');
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);

  async function submit() {
    const data = Object.fromEntries(fields.map(([name]) => [name, Number(values[name].trim().replace(',', '.'))]));
    if (fields.some(([name]) => !values[name].trim() || !Number.isFinite(data[name])) ||
        data.montant <= 0 || data.montant > 1000000 ||
        !Number.isInteger(data.anciennete) || data.anciennete < 0 || data.anciennete > 600 ||
        !Number.isInteger(data.freq_24h) || data.freq_24h < 0 || data.freq_24h > 500) {
      setResult({ erreur: 'Données saisies invalides.' });
      return;
    }
    const cleanKey = key.trim();
    if (!cleanKey || !/^[\x21-\x7e]+$/.test(cleanKey)) {
      setResult({ erreur: 'Saisissez la clé API de démonstration.' });
      return;
    }
    setBusy(true);
    setResult(null);
    try {
      setResult(await verifier(api, cleanKey, { ...data, nuit: night ? 1 : 0 }));
    } finally {
      setBusy(false);
    }
  }

  return (
    <ScrollView style={style.page} contentContainerStyle={style.layout} keyboardShouldPersistTaps="handled">
      <View style={style.header}>
        <Text style={style.kicker}>TP10 · APPLICATION EXPO</Text>
        <Text accessibilityRole="header" style={style.title}>Vérifier une transaction</Text>
        <Text style={style.sub}>Le montant et l’activité du compte alimentent la prévision de fraude.</Text>
      </View>
      <View style={style.card}>
        {fields.map(([name, label]) => (
          <View style={style.field} key={name}>
            <Text style={style.label}>{label}</Text>
            <TextInput accessibilityLabel={label} keyboardType="decimal-pad" style={style.input}
              editable={!busy} value={values[name]} onChangeText={(text) => setValues((previous) => ({ ...previous, [name]: text }))} />
          </View>
        ))}
        <View style={style.horizontal}>
          <Text style={style.label}>Transaction de nuit</Text>
          <Switch accessibilityLabel="Transaction de nuit" value={night} onValueChange={setNight} disabled={busy} />
        </View>
        <View style={style.field}>
          <Text style={style.label}>Clé API locale</Text>
          <TextInput accessibilityLabel="Clé API locale" style={style.input} secureTextEntry autoCapitalize="none"
            autoCorrect={false} editable={!busy} value={key} onChangeText={setKey} />
        </View>
        <Pressable accessibilityRole="button" accessibilityState={{ disabled: busy }} disabled={busy} onPress={submit} style={style.button}>
          {busy ? <ActivityIndicator color="white" /> : <Text style={style.buttonText}>Vérifier</Text>}
        </Pressable>
        {result && (result.erreur
          ? <Text accessibilityRole="alert" style={style.error}>{result.erreur}</Text>
          : <View accessible accessibilityLiveRegion="polite" style={style.result}>
              <Text style={style.resultTitle}>{result.fraude ? 'Fraude probable' : 'Transaction normale'}</Text>
              <Text style={style.label}>Probabilité {result.probabilite.toFixed(4).replace('.', ',')}</Text>
              <Text style={style.meta}>Modèle {result.version_modele} · Référence {result.id_requete}</Text>
            </View>)}
      </View>
    </ScrollView>
  );
}

const style = StyleSheet.create({
  page: { flex: 1, backgroundColor: '#eef3f3' },
  layout: { padding: 20, paddingTop: 36, alignItems: 'center' },
  header: { backgroundColor: '#173845', padding: 22, borderTopLeftRadius: 17, borderTopRightRadius: 17, width: '100%', maxWidth: 540 },
  kicker: { color: '#9ee0cc', fontSize: 13, fontWeight: '700', letterSpacing: 1 },
  title: { color: 'white', fontSize: 28, fontWeight: '750', marginVertical: 6 },
  sub: { color: '#d6e9e7', fontSize: 15 },
  card: { width: '100%', maxWidth: 540, padding: 21, backgroundColor: 'white', borderBottomLeftRadius: 17, borderBottomRightRadius: 17 },
  field: { gap: 5, marginBottom: 11 },
  label: { color: '#253f49', fontSize: 15, fontWeight: '600' },
  input: { borderColor: '#a3bcbf', borderWidth: 1, borderRadius: 8, color: '#193842', padding: 9, minHeight: 43, fontSize: 16 },
  horizontal: { justifyContent: 'space-between', flexDirection: 'row', alignItems: 'center', marginBottom: 10 },
  button: { backgroundColor: '#0b6859', minHeight: 46, alignItems: 'center', justifyContent: 'center', borderRadius: 9 },
  buttonText: { color: 'white', fontWeight: '700', fontSize: 16 },
  result: { backgroundColor: '#e4f5ee', borderRadius: 10, marginTop: 14, gap: 4, padding: 13 },
  resultTitle: { color: '#104738', fontSize: 20, fontWeight: '700' },
  meta: { color: '#335f60', fontSize: 14 },
  error: { backgroundColor: '#fbefec', color: '#892a26', borderRadius: 9, padding: 12, marginTop: 13 },
});
