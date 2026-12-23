import Constants from 'expo-constants';
import Head from 'expo-router/head';
import type { Metadata } from 'expo-router/server';
import { Alert, Linking, Platform, StyleSheet } from 'react-native';

import { BANK_VERSION, QUESTIONS, SHOWS_DRAFTS } from '@/data/bank';
import { PRO_CONFIG } from '@/pro/entitlements';
import { resetProgress, useProgress } from '@/store/progress';
import { spacing } from '@/theme';
import { Button, Card, Heading, Meta, Screen } from '@/ui';

export const PRIVACY_URL = 'https://t0as1.github.io/fe-electrical-prep/privacy.html';
export const SITE_URL = 'https://t0as1.github.io/fe-electrical-prep/';

export function generateMetadata(): Metadata {
  return { title: 'Settings · FE Electrical Exam Prep' };
}

export default function SettingsScreen() {
  const progress = useProgress();
  const answered = Object.keys(progress.answers).length;
  const email = PRO_CONFIG.supportEmail;
  const version = Constants.expoConfig?.version ?? '0.1.0';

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
  footer: { textAlign: 'center', marginTop: spacing.s },
});
