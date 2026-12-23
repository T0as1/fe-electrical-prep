import { router } from 'expo-router';
import type { Metadata } from 'expo-router/server';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { FREE_TOTAL } from '@/data/areas';
import { QUESTIONS, SHOWS_DRAFTS, countsByArea, type AreaCount } from '@/data/bank';
import { GameCard } from '@/game/GameCard';
import { TodayCard } from '@/home/TodayCard';
import { useEntitlement } from '@/pro/entitlements';
import { overallProgress, progressByArea, useProgress } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { Badge, Button, Heading, Meta, ProgressBar, Row, Screen, Title } from '@/ui';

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
            <Meta style={styles.flex}>
              Questions are still being reviewed. Spot a mistake? Use Report a problem under any explanation.
            </Meta>
          </Row>
        )}
      </View>

      <GameCard progress={progress} />

      <TodayCard progress={progress} pro={pro} />

      <Row style={styles.actions}>
        <Button title="Mock exam" kind="secondary" onPress={() => router.push('/exam')} style={styles.flex} />
        {!pro && <Button title="Get Pro" kind="secondary" onPress={() => router.push('/pro')} style={styles.flex} />}
      </Row>
      <Meta>
        {overall.answered} of {overall.total} questions answered
        {accuracy === null ? '' : ` · ${accuracy}% correct`}
        {lastExam ? ` · last mock exam ${lastExam.correct} of ${lastExam.questionIds.length}` : ''}
      </Meta>

      <Heading style={styles.sectionTitle}>Practice by area</Heading>
      <View style={styles.list}>
        {counts.map((item) => (
          <AreaRow
            key={item.area.id}
            item={item}
            pro={pro}
            answered={byArea.get(item.area.id)?.answered ?? 0}
            correct={byArea.get(item.area.id)?.correct ?? 0}
            stars={byArea.get(item.area.id)?.stars ?? 0}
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
  stars,
}: {
  item: AreaCount;
  pro: boolean;
  answered: number;
  correct: number;
  stars: number;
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
        <Row style={styles.between}>
          <Text style={[styles.rowTitle, { color: palette.text }]}>
            {area.number}. {area.name}
          </Text>
          <Text style={[styles.stars, { color: stars ? palette.warn : palette.border }]}>
            {'★'.repeat(stars)}
            {'☆'.repeat(5 - stars)}
          </Text>
        </Row>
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
  rowTitle: { fontSize: 16, fontWeight: '600', flex: 1 },
  stars: { fontSize: 13, letterSpacing: 1 },
  rowBar: { marginTop: spacing.xs, height: 5 },
  chevron: { fontSize: 22, marginLeft: spacing.s },
  footer: { textAlign: 'center', marginTop: spacing.m },
});
