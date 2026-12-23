import { router } from 'expo-router';
import Head from 'expo-router/head';
import type { Metadata } from 'expo-router/server';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { FREE_QUESTIONS, QUESTIONS } from '@/data/bank';
import { EXAM_SIZES, allowedSeconds } from '@/exam/generate';
import { abandonExam, startExam, useExamSession } from '@/exam/session';
import { useEntitlement } from '@/pro/entitlements';
import { useProgress } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { Badge, Button, Card, Heading, Meta, Screen } from '@/ui';

export function generateMetadata(): Metadata {
  return {
    title: 'Timed mock exams · FE Electrical Exam Prep',
    description:
      'Mock exams of 20, 55 or 110 questions in the proportions of the real FE Electrical and Computer exam, timed at the real pace, with results by area.',
  };
}

export default function ExamSetupScreen() {
  const palette = usePalette();
  const { pro } = useEntitlement();
  const { session } = useExamSession();
  const progress = useProgress();
  const pool = pro ? QUESTIONS : FREE_QUESTIONS;

  const begin = (size: number) => {
    startExam(size, pool);
    router.push('/exam/run');
  };

  return (
    <Screen>
      <Head>
        <title>{'Timed mock exams · FE Electrical Exam Prep'}</title>
      </Head>
      {session && (
        <Card style={{ borderColor: palette.accent }}>
          <Heading>An exam is in progress</Heading>
          <Meta>
            {session.picks.filter((p) => p !== null).length} of {session.questionIds.length} answered. The clock has
            kept running.
          </Meta>
          <Button title="Resume" onPress={() => router.push('/exam/run')} />
          <Button title="Abandon it" kind="danger" onPress={abandonExam} />
        </Card>
      )}

      <View style={styles.intro}>
        <Heading>Timed, in exam proportions</Heading>
        <Meta>
          Questions are drawn from the 17 areas in the same mix as the real exam, and the clock runs at the pace of the
          real exam: about 2.9 minutes per question. You can flag questions and come back to them. Explanations are
          shown after you submit.
        </Meta>
      </View>

      {EXAM_SIZES.map((size) => {
        const locked = !pro && size > 20;
        const minutes = allowedSeconds(size) / 60;
        const enough = pool.length >= size;
        return (
          <Pressable
            key={size}
            accessibilityRole="button"
            disabled={!enough && !locked}
            onPress={() => (locked ? router.push('/pro') : begin(size))}
            style={({ pressed }) => [
              styles.sizeRow,
              {
                backgroundColor: palette.card,
                borderColor: palette.border,
                opacity: pressed ? 0.7 : enough || locked ? 1 : 0.5,
              },
            ]}
          >
            <View style={styles.sizeText}>
              <Text style={[styles.sizeTitle, { color: palette.text }]}>
                {size} questions ·{' '}
                {minutes >= 60
                  ? `${Math.floor(minutes / 60)} h ${minutes % 60 ? `${minutes % 60} min` : ''}`
                  : `${minutes} min`}
              </Text>
              <Meta>
                {size === 110
                  ? 'The full length of the real exam.'
                  : size === 55
                    ? 'Half an exam: a solid afternoon session.'
                    : pro
                      ? 'A quick check across all areas.'
                      : `Mini exam from the ${FREE_QUESTIONS.length} free questions.`}
              </Meta>
            </View>
            {locked ? <Badge label="PRO" /> : <Text style={[styles.chevron, { color: palette.muted }]}>›</Text>}
          </Pressable>
        );
      })}

      {progress.exams.length > 0 && (
        <>
          <Heading style={styles.historyTitle}>Past exams</Heading>
          {progress.exams.map((exam) => {
            const pct = Math.round((exam.correct / exam.questionIds.length) * 100);
            const date = new Date(exam.finishedAt);
            return (
              <Pressable
                key={exam.id}
                accessibilityRole="link"
                onPress={() => router.push({ pathname: '/exam/result/[id]', params: { id: exam.id } })}
                style={({ pressed }) => [
                  styles.sizeRow,
                  { backgroundColor: palette.card, borderColor: palette.border, opacity: pressed ? 0.7 : 1 },
                ]}
              >
                <View style={styles.sizeText}>
                  <Text style={[styles.sizeTitle, { color: palette.text }]}>
                    {exam.correct} of {exam.questionIds.length} · {pct}%
                  </Text>
                  <Meta>
                    {date.toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })} ·{' '}
                    {Math.round(exam.usedSeconds / 60)} min used
                  </Meta>
                </View>
                <Text style={[styles.chevron, { color: palette.muted }]}>›</Text>
              </Pressable>
            );
          })}
        </>
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  intro: { gap: spacing.xs },
  sizeRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.s,
    padding: spacing.m,
    borderRadius: 14,
    borderWidth: StyleSheet.hairlineWidth,
  },
  sizeText: { flex: 1, gap: spacing.xs },
  sizeTitle: { fontSize: 16, fontWeight: '600' },
  chevron: { fontSize: 22 },
  historyTitle: { marginTop: spacing.s },
});
