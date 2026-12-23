import { router } from 'expo-router';
import type { Metadata } from 'expo-router/server';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { FREE_TOTAL } from '@/data/areas';
import { QUESTIONS, SHOWS_DRAFTS, countsByArea, type AreaCount } from '@/data/bank';
import { useEntitlement } from '@/pro/entitlements';
import { overallProgress, progressByArea, useProgress } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { Badge, Button, Card, Heading, Meta, ProgressBar, Row, Screen, Title } from '@/ui';

export function generateMetadata(): Metadata {
  return {
    title: 'FE Electrical Exam Prep: practice questions and mock exams',
    description:
      'Original practice questions and timed mock exams for the FE Electrical and Computer exam, with worked explanations. 30 questions free, no account needed.',
  };
}

export default function HomeScreen() {
  const palette = usePalette();
  const progress = useProgress();
  const { pro } = useEntitlement();
  const overall = overallProgress(progress);
  const byArea = new Map(progressByArea(progress).map((r) => [r.area, r]));
  const counts = countsByArea();
  const accuracy = overall.answered ? Math.round((overall.correct / overall.answered) * 100) : null;
  const lastExam = progress.exams[0];

  return (
    <Screen>
      <View style={styles.hero}>
        <Title>Practice for the FE Electrical and Computer exam</Title>
        <Meta>
          {QUESTIONS.length} original questions across all 17 areas, each with a worked explanation.
          {pro ? ' Pro: everything is open.' : ` ${FREE_TOTAL} are free; Pro opens the rest.`}
        </Meta>
        {SHOWS_DRAFTS && (
          <Row>
            <Badge label="BETA" color={palette.warn} />
            <Meta style={styles.flex}>Questions are still being reviewed. Spot a mistake? Tell us from Settings.</Meta>
          </Row>
        )}
      </View>

      <Card>
        <Row style={styles.between}>
          <Heading>Your progress</Heading>
          <Meta>
            {overall.answered} of {overall.total} answered
          </Meta>
        </Row>
        <ProgressBar value={overall.total ? overall.answered / overall.total : 0} />
        <Meta>
          {accuracy === null
            ? 'Answer a few questions and your accuracy shows up here.'
            : `${accuracy}% correct so far.`}
          {lastExam && ` Last mock exam: ${lastExam.correct} of ${lastExam.questionIds.length}.`}
        </Meta>
        <Row style={styles.actions}>
          <Button title="Mock exam" onPress={() => router.push('/exam')} style={styles.flex} />
          {!pro && <Button title="Get Pro" kind="secondary" onPress={() => router.push('/pro')} style={styles.flex} />}
        </Row>
      </Card>

      <Heading style={styles.sectionTitle}>Practice by area</Heading>
      <View style={styles.list}>
        {counts.map((item) => (
          <AreaRow
            key={item.area.id}
            item={item}
            pro={pro}
            answered={byArea.get(item.area.id)?.answered ?? 0}
            correct={byArea.get(item.area.id)?.correct ?? 0}
          />
        ))}
      </View>
      <Meta style={styles.footer}>Not affiliated with or endorsed by NCEES. All questions are original.</Meta>
    </Screen>
  );
}

function AreaRow({
  item,
  pro,
  answered,
  correct,
}: {
  item: AreaCount;
  pro: boolean;
  answered: number;
  correct: number;
}) {
  const palette = usePalette();
  const { area, count, free } = item;
  const open = pro ? count : free;

  return (
    <Pressable
      accessibilityRole="link"
      onPress={() => router.push({ pathname: '/area/[id]', params: { id: area.id } })}
      style={({ pressed }) => [
        styles.row,
        {
          backgroundColor: palette.card,
          borderColor: palette.border,
          opacity: pressed ? 0.7 : 1,
        },
      ]}
    >
      <View style={styles.rowText}>
        <Text style={[styles.rowTitle, { color: palette.text }]}>
          {area.number}. {area.name}
        </Text>
        <Meta>
          {area.range[0]} to {area.range[1]} on the exam · {count} questions
          {pro ? '' : ` · ${open} free`}
          {answered > 0 ? ` · ${correct}/${answered} right` : ''}
        </Meta>
        <ProgressBar
          value={count ? answered / count : 0}
          color={answered && correct / answered >= 0.7 ? palette.correct : palette.accent}
          style={styles.rowBar}
        />
      </View>
      <Text style={[styles.chevron, { color: palette.muted }]}>›</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  hero: { gap: spacing.s },
  between: { justifyContent: 'space-between' },
  actions: { marginTop: spacing.xs },
  sectionTitle: { marginTop: spacing.s },
  list: { gap: spacing.s },
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: spacing.m,
    borderRadius: 14,
    borderWidth: StyleSheet.hairlineWidth,
  },
  rowText: { flex: 1, gap: spacing.xs },
  rowTitle: { fontSize: 16, fontWeight: '600' },
  rowBar: { marginTop: spacing.xs, height: 5 },
  chevron: { fontSize: 22, marginLeft: spacing.s },
  footer: { textAlign: 'center', marginTop: spacing.m },
});
