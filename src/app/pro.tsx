import Head from 'expo-router/head';
import type { Metadata } from 'expo-router/server';
import { useState } from 'react';
import { Linking, Platform, StyleSheet, Text, TextInput, View } from 'react-native';

import { FREE_TOTAL } from '@/data/areas';
import { QUESTIONS } from '@/data/bank';
import { PRO_CONFIG, activateLicenseKey, isSaleConfigured, removeLicenseKey, useEntitlement } from '@/pro/entitlements';
import { spacing, usePalette } from '@/theme';
import { Badge, Button, Card, Heading, Meta, Row, Screen, Title } from '@/ui';

const PLANS = [
  { id: 'monthly', name: 'Monthly', price: PRO_CONFIG.prices.monthly, note: 'Renews each month until you cancel.' },
  { id: 'pass3', name: '3-month pass', price: PRO_CONFIG.prices.pass3, note: 'One payment. Ends by itself.' },
  {
    id: 'pass6',
    name: '6-month pass',
    price: PRO_CONFIG.prices.pass6,
    note: 'One payment. The best value if your exam is a while away.',
  },
] as const;

export function generateMetadata(): Metadata {
  return {
    title: 'Pro · FE Electrical Exam Prep',
    description: 'Pro opens every question in the bank and full-length mock exams. Monthly, or a 3- or 6-month pass.',
  };
}

export default function ProScreen() {
  const palette = usePalette();
  const { pro, state } = useEntitlement();
  const [key, setKey] = useState('');
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<{ text: string; ok: boolean } | null>(null);
  const onSale = isSaleConfigured();

  const activate = async () => {
    if (!key.trim()) return;
    setBusy(true);
    setMessage(null);
    const result = await activateLicenseKey(key);
    setBusy(false);
    if (result.ok) {
      setKey('');
      setMessage({ text: 'Pro is active on this device.', ok: true });
    } else if (result.reason === 'invalid') {
      setMessage({
        text: 'That key was not accepted. Check it against your purchase email; keys look like FEPREP-XXXX-….',
        ok: false,
      });
    } else if (result.reason === 'unconfigured') {
      setMessage({ text: 'Keys cannot be checked yet; Pro is not on sale.', ok: false });
    } else {
      setMessage({ text: 'Could not reach the server. Check your connection and try again.', ok: false });
    }
  };

  return (
    <Screen>
      <Head>
        <title>{'Pro · FE Electrical Exam Prep'}</title>
      </Head>
      <View style={styles.hero}>
        <Row>
          <Title>Pro</Title>
          {pro && <Badge label="ACTIVE" color={palette.correct} />}
        </Row>
        <Meta>
          The free version has {FREE_TOTAL} questions and a 20-question mini exam. Pro opens all {QUESTIONS.length}{' '}
          questions in every area, mock exams of 55 and 110 questions, and everything added to the bank later.
        </Meta>
      </View>

      {pro ? (
        <Card>
          <Heading>Pro is active on this device</Heading>
          <Meta>
            {state.expiresAt
              ? `Your pass runs until ${new Date(state.expiresAt).toLocaleDateString(undefined, { day: 'numeric', month: 'long', year: 'numeric' })}.`
              : 'Your subscription is checked about once a day; it stays active until it is cancelled.'}
          </Meta>
          <Meta>To use Pro on another device, enter the same key there.</Meta>
          <Button title="Remove the key from this device" kind="danger" onPress={removeLicenseKey} />
        </Card>
      ) : (
        <>
          {Platform.OS === 'web' ? (
            PLANS.map((plan) => {
              const url = PRO_CONFIG.checkout[plan.id];
              return (
                <Card key={plan.id}>
                  <Row style={styles.between}>
                    <Heading>{plan.name}</Heading>
                    <Text style={[styles.price, { color: palette.text }]}>{plan.price}</Text>
                  </Row>
                  <Meta>{plan.note}</Meta>
                  <Button
                    title={url ? 'Buy' : 'Not on sale yet'}
                    disabled={!url}
                    onPress={() => void Linking.openURL(url)}
                  />
                </Card>
              );
            })
          ) : (
            <Card>
              <Heading>Coming to the app stores</Heading>
              <Meta>
                On Android and iOS, Pro will be sold through Google Play and the App Store. Until then, a key bought on
                the web works here too.
              </Meta>
            </Card>
          )}

          <Card>
            <Heading>Have a license key?</Heading>
            <Meta>
              After you buy, the key is in the purchase email and on the receipt page. Paste it here. It works on any
              device, as many as you own.
            </Meta>
            <TextInput
              value={key}
              onChangeText={setKey}
              placeholder="FEPREP-XXXX-XXXX-XXXX-XXXX"
              placeholderTextColor={palette.muted}
              autoCapitalize="characters"
              autoCorrect={false}
              editable={!busy}
              onSubmitEditing={activate}
              style={[
                styles.input,
                { color: palette.text, borderColor: palette.border, backgroundColor: palette.background },
              ]}
            />
            <Button
              title={busy ? 'Checking…' : 'Activate'}
              disabled={busy || !key.trim() || !onSale}
              onPress={activate}
            />
            {message && <Meta style={{ color: message.ok ? palette.correct : palette.wrong }}>{message.text}</Meta>}
            {!onSale && <Meta>Pro is not on sale yet; this will work the day it is.</Meta>}
          </Card>
        </>
      )}

      <Meta>
        Payments on the web are handled by Polar, our merchant of record, which also takes care of sales tax. We never
        see your card details. Not affiliated with or endorsed by NCEES.
      </Meta>
    </Screen>
  );
}

const styles = StyleSheet.create({
  hero: { gap: spacing.s },
  between: { justifyContent: 'space-between' },
  price: { fontSize: 17, fontWeight: '700' },
  input: {
    borderWidth: 1,
    borderRadius: 10,
    paddingHorizontal: spacing.m,
    paddingVertical: 12,
    fontSize: 16,
    letterSpacing: 1,
  },
});
