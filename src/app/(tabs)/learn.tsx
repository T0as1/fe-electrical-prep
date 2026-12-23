import { router } from 'expo-router';
import type { Metadata } from 'expo-router/server';
import type { ReactNode } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { SECTIONS, type Section } from '@/data/areas';
import { QUESTIONS, countsByArea, type AreaCount } from '@/data/bank';
import { CHAPTER_TOTAL } from '@/data/chapters';
import { useEntitlement } from '@/pro/entitlements';
import { progressByArea, useProgress } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { Heading, Meta, ProgressBar, Row, Screen } from '@/ui';

export function generateMetadata(): Metadata {
  return {
    title: 'Learn: the 17 areas of the FE Electrical exam · FE Electrical Exam Prep',
    description:
      'The 17 knowledge areas of the FE Electrical and Computer exam, each split into chapters in teaching order with practice questions from easy to hard.',
  };
}

/**
 * The Learn tab: the 17 areas of the exam in four sections, each area a
 * course of numbered chapters. Tapping an area opens its chapters.
 */
export default function LearnScreen() {
  const progress = useProgress();
  const { pro } = useEntitlement();
  const byArea = new Map(progressByArea(progress).map((r) => [r.area, r]));
  const counts = countsByArea();

  return (
    <Screen>
      <Meta>
        {QUESTIONS.length} questions in {CHAPTER_TOTAL} chapters. Each area runs like a short course: chapters in
        teaching order, questions from easy to hard.
      </Meta>
      {SECTIONS.map((section) => (
        <SectionBlock key={section.id} section={section}>
          {counts
            .filter((item) => item.area.section === section.id)
            .map((item) => (
              <AreaRow
                key={item.area.id}
                item={item}
                pro={pro}
                answered={byArea.get(item.area.id)?.answered ?? 0}
                correct={byArea.get(item.area.id)?.correct ?? 0}
                stars={byArea.get(item.area.id)?.stars ?? 0}
              />
            ))}
        </SectionBlock>
      ))}
      <Meta style={styles.footer}>Not affiliated with or endorsed by NCEES. All questions are original.</Meta>
    </Screen>
  );
}

function SectionBlock({ section, children }: { section: Section; children: ReactNode }) {
  return (
    <View style={styles.section}>
      <View style={styles.sectionHead}>
        <Heading>{section.title}</Heading>
        <Meta>{section.blurb}</Meta>
      </View>
      <View style={styles.list}>{children}</View>
    </View>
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
  const { area, count, free, chapters } = item;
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
          {chapters} chapters · {count} questions
          {pro ? '' : ` · ${open} free`}
          {answered > 0 ? ` · ${correct}/${answered} right` : ''}
          {' · '}
          {area.range[0]} to {area.range[1]} on the exam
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
  between: { justifyContent: 'space-between' },
  section: { gap: spacing.s, marginTop: spacing.s },
  sectionHead: { gap: 2 },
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
