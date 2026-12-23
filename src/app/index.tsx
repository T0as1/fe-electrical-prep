import { router } from 'expo-router';
import type { Metadata } from 'expo-router/server';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { AREA_BY_ID, FREE_TOTAL, type AreaId } from '@/data/areas';
import {
  QUESTIONS,
  SHOWS_DRAFTS,
  countsByArea,
  isFreeQuestion,
  questionById,
  questionsInArea,
  type AreaCount,
} from '@/data/bank';
import { GameCard } from '@/game/GameCard';
import { useEntitlement } from '@/pro/entitlements';
import { overallProgress, progressByArea, useProgress, type Progress } from '@/store/progress';
import { display, spacing, usePalette } from '@/theme';
import { Badge, Button, Heading, Meta, ProgressBar, Row, Screen, Title } from '@/ui';

/** Where to pick up: the next open, unanswered question in the area practised most recently. */
function continuePoint(
  progress: Progress,
  pro: boolean,
): { areaId: AreaId; questionId: string; done: number; open: number } | null {
  let latest: { id: string; at: string } | null = null;
  for (const [id, a] of Object.entries(progress.answers)) {
    if (!latest || a.at > latest.at) latest = { id, at: a.at };
  }
  const areaId = latest ? questionById(latest.id)?.area : undefined;
  const order: AreaId[] = areaId ? [areaId] : [];
  for (const a of countsByArea()) if (a.area.id !== areaId) order.push(a.area.id);
  for (const candidate of order) {
    const open = questionsInArea(candidate).filter((q) => pro || isFreeQuestion(q.id));
    const next = open.find((q) => !progress.answers[q.id]);
    if (next) {
      return {
        areaId: candidate,
        questionId: next.id,
        done: open.length - open.filter((q) => !progress.answers[q.id]).length,
        open: open.length,
      };
    }
  }
  return null;
}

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
  const resume = continuePoint(progress, pro);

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
            <Meta style={styles.flex}>Questions are still being reviewed. Spot a mistake? Use Report a problem under any explanation.</Meta>
          </Row>
        )}
      </View>

      <GameCard progress={progress} />

      {resume && (
        <Pressable
          accessibilityRole="button"
          onPress={() => router.push({ pathname: '/question/[id]', params: { id: resume.questionId } })}
          style={({ pressed }) => [styles.resume, { backgroundColor: palette.accent, opacity: pressed ? 0.85 : 1 }]}
        >
          <View style={styles.flex}>
            <Text style={[styles.resumeTitle, display('700'), { color: palette.onAccent }]}>
              {overall.answered === 0 ? 'Start practising' : 'Continue'}
            </Text>
            <Text style={[styles.resumeMeta, { color: palette.onAccent }]}>
              {AREA_BY_ID[resume.areaId].name} · {resume.done} of {resume.open} done
            </Text>
          </View>
          <Text style={[styles.resumeArrow, { color: palette.onAccent }]}>→</Text>
        </Pressable>
      )}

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
  resume: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.m,
    padding: spacing.m,
    borderRadius: 14,
  },
  resumeTitle: { fontSize: 18, lineHeight: 24 },
  resumeMeta: { fontSize: 14, lineHeight: 20, opacity: 0.9 },
  resumeArrow: { fontSize: 26, ...display('700') },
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
