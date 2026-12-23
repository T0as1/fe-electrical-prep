import Constants from 'expo-constants';
import Head from 'expo-router/head';
import type { Metadata } from 'expo-router/server';
import { useState } from 'react';
import { Alert, Linking, Platform, StyleSheet, Switch, TextInput, View } from 'react-native';

import { BANK_VERSION, QUESTIONS, SHOWS_DRAFTS } from '@/data/bank';
import { play, setSoundOn, useSoundOn } from '@/learn/sound';
import { PRO_CONFIG } from '@/pro/entitlements';
import { exportProgress, importProgress, resetProgress, useProgress } from '@/store/progress';
import { monospace, spacing, usePalette } from '@/theme';
import { Button, Card, Heading, Meta, Row, Screen } from '@/ui';

export const PRIVACY_URL = 'https://t0as1.github.io/fe-electrical-prep/privacy.html';
export const SITE_URL = 'https://t0as1.github.io/fe-electrical-prep/';

export function generateMetadata(): Metadata {
  return { title: 'Settings · FE Electrical Exam Prep' };
}

export default function SettingsScreen() {
  const palette = usePalette();
  const progress = useProgress();
  const answered = Object.keys(progress.answers).length;
  const email = PRO_CONFIG.supportEmail;
  const version = Constants.expoConfig?.version ?? '0.1.0';
  const [code, setCode] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [pasted, setPasted] = useState('');
  const [imported, setImported] = useState<'ok' | 'bad' | null>(null);
  const soundOn = useSoundOn();

  const showCode = () => {
    setCode(exportProgress());
    setCopied(false);
  };
  const copyCode = async () => {
    if (!code) return;
    try {
      if (Platform.OS === 'web' && typeof navigator !== 'undefined' && navigator.clipboard) {
        await navigator.clipboard.writeText(code);
        setCopied(true);
      }
    } catch {
      setCopied(false);
    }
  };
  const doImport = () => {
    const apply = () => {
      const ok = importProgress(pasted);
      setImported(ok ? 'ok' : 'bad');
      if (ok) setPasted('');
    };
    const message = 'This replaces the progress on this device with the pasted code. Continue?';
    if (Platform.OS === 'web') {
      if (window.confirm(message)) apply();
      return;
    }
    Alert.alert('Import progress', message, [
      { text: 'Cancel', style: 'cancel' },
      { text: 'Replace', style: 'destructive', onPress: apply },
    ]);
  };

  const confirmReset = () => {
    const message = `This clears ${answered} saved answers, ${progress.exams.length} exam results, your XP, streak and the robot's unlocks on this device. It does not touch a Pro key.`;
    if (Platform.OS === 'web') {
      if (window.confirm(message)) resetProgress();
      return;
    }
    Alert.alert('Reset progress', message, [
      { text: 'Cancel', style: 'cancel' },
      { text: 'Reset', style: 'destructive', onPress: resetProgress },
    ]);
  };

  /** By email once a support address exists; until then a prefilled GitHub issue. */
  const report = () => {
    const subject = encodeURIComponent('FE Electrical Exam Prep: a problem with a question');
    const body = encodeURIComponent('Question id (shown at the top of the question):\n\nWhat is wrong:\n');
    const url = email
      ? `mailto:${email}?subject=${subject}&body=${body}`
      : `https://github.com/T0as1/fe-electrical-prep/issues/new?title=${encodeURIComponent('Question ')}&body=${body}&labels=question`;
    void Linking.openURL(url);
  };

  return (
    <Screen>
      <Head>
        <title>{'Settings · FE Electrical Exam Prep'}</title>
      </Head>
      <Card>
        <Heading>About</Heading>
        <Meta>
          FE Electrical Exam Prep {version} · bank v{BANK_VERSION} with {QUESTIONS.length} questions.
        </Meta>
        <Meta>
          Every question is original, written for this app, with a worked explanation that points to the topic in the
          free reference handbook you will use on exam day.
        </Meta>
        {SHOWS_DRAFTS && (
          <Meta>
            This is the beta: the questions are still going through review. If one looks wrong, we want to know.
          </Meta>
        )}
      </Card>

      <Card>
        <Heading>Lessons</Heading>
        <Row style={styles.between}>
          <View style={styles.flex}>
            <Meta>Sounds: a soft tick between steps, a note for right and wrong, the hum in the playgrounds.</Meta>
          </View>
          <Switch
            value={soundOn}
            onValueChange={(on) => {
              setSoundOn(on);
              if (on) play('correct');
            }}
            accessibilityLabel="Lesson sounds"
            trackColor={{ true: palette.accent, false: palette.border }}
          />
        </Row>
        <Meta>{"Listen, on every lesson step, reads it aloud with the device's voice."}</Meta>
      </Card>

      <Card>
        <Heading>Your data</Heading>
        <Meta>
          Answers and exam results stay on this device{Platform.OS === 'web' ? ' (in this browser)' : ''}. There is no
          account and nothing is sent to us.
        </Meta>
        <Button
          title="Reset progress"
          kind="danger"
          onPress={confirmReset}
          disabled={answered === 0 && progress.exams.length === 0}
        />
      </Card>

      <Card>
        <Heading>Move your progress to another device</Heading>
        <Meta>
          Your answers, XP and robot live only here. To carry them to a phone or another browser, show the transfer code
          on this device and paste it on the other one.
        </Meta>
        {code ? (
          <>
            <TextInput
              value={code}
              editable={false}
              multiline
              selectTextOnFocus
              accessibilityLabel="Your transfer code"
              style={[
                styles.codeBox,
                {
                  color: palette.text,
                  borderColor: palette.border,
                  backgroundColor: palette.cardAlt,
                  fontFamily: monospace,
                },
              ]}
            />
            <Row>
              {Platform.OS === 'web' && (
                <Button
                  title={copied ? 'Copied' : 'Copy code'}
                  kind="secondary"
                  onPress={() => void copyCode()}
                  style={styles.flex}
                />
              )}
              <Button title="Hide" kind="secondary" onPress={() => setCode(null)} style={styles.flex} />
            </Row>
          </>
        ) : (
          <Button
            title="Show my transfer code"
            kind="secondary"
            onPress={showCode}
            disabled={answered === 0 && progress.exams.length === 0}
          />
        )}
        <TextInput
          value={pasted}
          onChangeText={(t) => {
            setPasted(t);
            setImported(null);
          }}
          placeholder="Paste a transfer code from another device"
          placeholderTextColor={palette.muted}
          autoCapitalize="none"
          autoCorrect={false}
          multiline
          accessibilityLabel="Paste a transfer code"
          style={[styles.pasteBox, { color: palette.text, borderColor: palette.border, backgroundColor: palette.card }]}
        />
        <Button
          title="Import and replace this device's progress"
          kind="secondary"
          onPress={doImport}
          disabled={!pasted.trim()}
        />
        {imported === 'ok' && <Meta>Imported. Your progress is now what the other device had.</Meta>}
        {imported === 'bad' && <Meta>That does not look like a transfer code from this app.</Meta>}
      </Card>

      <Card>
        <Heading>Contact and legal</Heading>
        <Button title="Report a problem with a question" kind="secondary" onPress={report} />
        <Meta>
          {email
            ? `Opens an email to ${email}.`
            : 'Opens a prefilled issue on GitHub (a GitHub account is needed). Every question also has a "Report a problem" link under its explanation.'}
        </Meta>
        <Button title="Privacy policy" kind="secondary" onPress={() => void Linking.openURL(PRIVACY_URL)} />
        <Button
          title="Source and issue tracker on GitHub"
          kind="secondary"
          onPress={() => void Linking.openURL('https://github.com/T0as1/fe-electrical-prep')}
        />
      </Card>

      <Meta style={styles.footer}>
        FE Electrical Exam Prep is an independent study resource. It is not affiliated with or endorsed by NCEES. All
        questions are original.
      </Meta>
    </Screen>
  );
}

const styles = StyleSheet.create({
  between: { justifyContent: 'space-between', alignItems: 'center' },
  flex: { flex: 1 },
  codeBox: {
    minHeight: 72,
    maxHeight: 120,
    borderWidth: StyleSheet.hairlineWidth,
    borderRadius: 10,
    padding: spacing.s,
    fontSize: 11,
  },
  pasteBox: {
    minHeight: 56,
    borderWidth: 1,
    borderRadius: 10,
    padding: spacing.s,
    fontSize: 13,
  },
  footer: { textAlign: 'center', marginTop: spacing.s },
});
