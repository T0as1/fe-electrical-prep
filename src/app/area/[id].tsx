import { Stack, router, useLocalSearchParams } from 'expo-router';
import Head from 'expo-router/head';
import { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import type { Metadata } from 'expo-router/server';

import { AREAS, AREA_BY_ID, type AreaId } from '@/data/areas';
import { chaptersInArea, isFreeQuestion, questionsInArea, type ChapterQuestions } from '@/data/bank';
import type { Question } from '@/data/types';
import { useEntitlement } from '@/pro/entitlements';
import { useProgress, type Progress } from '@/store/progress';
import { display, spacing, usePalette } from '@/theme';
import { Button, Card, Chip, Heading, Meta, ProgressBar, Row, Screen } from '@/ui';
import { RichText } from '@/ui/RichText';

type Filter = 'all' | 'todo' | 'wrong' | 'right';

/** One pre-rendered page per area on the web. */
export function generateStaticParams(): { id: string }[] {
  return AREAS.map((a) => ({ id: a.id }));
}

export function generateMetadata(_request: undefined, params: Record<string, string | string[]>): Metadata {
  const area = AREA_BY_ID[String(params.id) as AreaId];
  if (!area) return { title: 'FE Electrical Exam Prep' };
  return {
    title: `${area.name} practice questions · FE Electrical Exam Prep`,
    description: `Original ${area.name} practice questions for the FE Electrical and Computer exam in ${chaptersInArea(area.id).length} chapters, with worked explanations. ${area.range[0]} to ${area.range[1]} questions on the real exam come from this area.`,
  };
}

function statusOf(progress: Progress, qid: string): Filter {
  const a = progress.answers[qid];
  return a ? (a.correct ? 'right' : 'wrong') : 'todo';
}

/**
 * An area as a short course: its chapters in teaching order, each a numbered
 * section of questions from easy to hard, with the filters (to do, wrong,
 * right) cutting across all of them.
 */
export default function AreaScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const area = AREA_BY_ID[id as AreaId];
  const progress = useProgress();
  const { pro } = useEntitlement();
  const [filter, setFilter] = useState<Filter>('all');

  if (!area) {
    return (
      <Screen>
        <Meta>Unknown area.</Meta>
      </Screen>
    );
  }

  const questions = questionsInArea(area.id);
  const chapters = chaptersInArea(area.id);
  const open = (q: Question) => pro || isFreeQuestion(q.id);
  const openIds = questions.filter(open).map((q) => q.id);
  const answered = openIds.filter((qid) => progress.answers[qid]).length;
  const correct = openIds.filter((qid) => progress.answers[qid]?.correct).length;
  const nextQuestion = questions.find((q) => open(q) && !progress.answers[q.id]) ?? questions.find(open);
  const nextChapter = nextQuestion && chapters.find((c) => c.questions.includes(nextQuestion));
  const counts = { all: questions.length, todo: 0, wrong: 0, right: 0 };
  for (const q of questions) counts[statusOf(progress, q.id)] += 1;
  const matches = (q: Question) => filter === 'all' || statusOf(progress, q.id) === filter;
  const firstShown = questions.find((q) => matches(q) && open(q));
  const shownChapters = chapters.filter((c) => c.questions.some(matches));

  return (
    <>
      <Head>
        <title>{`${area.name} practice questions · FE Electrical Exam Prep`}</title>
      </Head>
      <Stack.Screen options={{ title: area.name }} />
      <Screen>
        <Card>
          <Heading>
            {area.number}. {area.name}
          </Heading>
          <Meta>
            {chapters.length} chapters · {questions.length} questions
            {pro ? '' : ` · ${openIds.length} free`}
            {' · '}
            {area.range[0]} to {area.range[1]} on the real exam
            {answered ? ` · ${correct} of ${answered} right` : ''}
          </Meta>
          <ProgressBar value={openIds.length ? answered / openIds.length : 0} />
          {nextQuestion && nextChapter && (
            <Button
              title={
                answered === 0
                  ? `Start chapter 1: ${chapters[0].chapter.title}`
                  : answered < openIds.length
                    ? `Continue chapter ${nextChapter.chapter.number}: ${nextChapter.chapter.title}`
                    : 'Practise again from chapter 1'
              }
              onPress={() =>
                router.push({
                  pathname: '/question/[id]',
                  params: { id: nextQuestion.id },
                })
              }
            />
          )}
          {!pro && openIds.length < questions.length && (
            <Button
              title={`Unlock the other ${questions.length - openIds.length} with Pro`}
              kind="secondary"
              onPress={() => router.push('/pro')}
            />
          )}
        </Card>

        <Row style={styles.filters}>
          <Chip label="All" count={counts.all} selected={filter === 'all'} onPress={() => setFilter('all')} />
          <Chip label="To do" count={counts.todo} selected={filter === 'todo'} onPress={() => setFilter('todo')} />
          <Chip label="Wrong" count={counts.wrong} selected={filter === 'wrong'} onPress={() => setFilter('wrong')} />
          <Chip label="Right" count={counts.right} selected={filter === 'right'} onPress={() => setFilter('right')} />
        </Row>
        {filter === 'wrong' && firstShown && (
          <Button
            title={`Retry the ${counts.wrong} you got wrong`}
            kind="secondary"
            onPress={() => router.push({ pathname: '/question/[id]', params: { id: firstShown.id, mode: 'wrong' } })}
          />
        )}
        {shownChapters.length === 0 && (
          <Meta style={styles.empty}>
            {filter === 'wrong'
              ? 'Nothing wrong here yet.'
              : filter === 'todo'
                ? 'All done in this area.'
                : 'Nothing right yet.'}
          </Meta>
        )}

        {shownChapters.map((entry) => (
          <ChapterSection key={entry.chapter.id} entry={entry} progress={progress} pro={pro} matches={matches} />
        ))}
      </Screen>
    </>
  );
}

function ChapterSection({
  entry,
  progress,
  pro,
  matches,
}: {
  entry: ChapterQuestions;
  progress: Progress;
  pro: boolean;
  matches: (q: Question) => boolean;
}) {
  const palette = usePalette();
  const { chapter, questions } = entry;
  const done = questions.filter((q) => progress.answers[q.id]).length;
  const right = questions.filter((q) => progress.answers[q.id]?.correct).length;
  const locked = questions.filter((q) => !pro && !isFreeQuestion(q.id)).length;

  return (
    <View style={styles.chapter}>
      <Row style={styles.chapterHead}>
        <View style={[styles.chapterNumber, { backgroundColor: palette.accentSoft }]}>
          <Text style={[styles.chapterNumberText, { color: palette.accent }]}>{chapter.number}</Text>
        </View>
        <View style={styles.flex}>
          <Text style={[styles.chapterTitle, { color: palette.text }]}>{chapter.title}</Text>
          <Meta>
            {questions.length} questions
            {done ? ` · ${right} of ${done} right` : ''}
            {locked ? ` · ${locked} in Pro` : ''}
          </Meta>
        </View>
        <Text style={[styles.chapterDone, { color: done === questions.length ? palette.correct : palette.muted }]}>
          {done}/{questions.length}
        </Text>
      </Row>
      <ProgressBar
        value={questions.length ? done / questions.length : 0}
        color={done && right / done >= 0.7 ? palette.correct : palette.accent}
        style={styles.chapterBar}
      />
      <View style={styles.list}>
        {questions.map((item, i) =>
          matches(item) ? (
            <QuestionRow key={item.id} item={item} label={`${chapter.number}.${i + 1}`} progress={progress} pro={pro} />
          ) : null,
        )}
      </View>
    </View>
  );
}

function QuestionRow({ item, label, progress, pro }: { item: Question; label: string; progress: Progress; pro: boolean }) {
  const palette = usePalette();
  const locked = !pro && !isFreeQuestion(item.id);
  const answer = progress.answers[item.id];
  const mark = locked ? '🔒' : answer ? (answer.correct ? '✓' : '✗') : '';
  const markColor = answer ? (answer.correct ? palette.correct : palette.wrong) : palette.muted;
  return (
    <Pressable
      accessibilityRole="link"
      onPress={() => router.push(locked ? '/pro' : { pathname: '/question/[id]', params: { id: item.id } })}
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
        <Row style={styles.rowTop}>
          <Text style={[styles.rowTitle, { color: locked ? palette.muted : palette.text }]}>
            {label} {item.topic.charAt(0).toUpperCase()}{item.topic.slice(1)}
          </Text>
          <Text style={[styles.difficulty, { color: palette.muted }]} accessibilityLabel={`difficulty ${item.difficulty} of 3`}>
            {'●'.repeat(item.difficulty)}
            {'○'.repeat(3 - item.difficulty)}
          </Text>
        </Row>
        <RichText style={[styles.stemPreview, { color: palette.muted }]} numberOfLines={locked ? 1 : 2}>
          {locked ? 'Pro question' : item.stem}
        </RichText>
      </View>
      <Text style={[styles.mark, { color: markColor }]}>{mark}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  filters: { flexWrap: 'wrap' },
  empty: { textAlign: 'center', paddingVertical: spacing.m },
  chapter: { gap: spacing.s, marginTop: spacing.s },
  chapterHead: { alignItems: 'center' },
  chapterNumber: { width: 32, height: 32, borderRadius: 16, alignItems: 'center', justifyContent: 'center' },
  chapterNumberText: { ...display('700'), fontSize: 15 },
  chapterTitle: { ...display('700'), fontSize: 17 },
  chapterDone: { fontSize: 13, fontWeight: '600' },
  chapterBar: { height: 4 },
  stemPreview: { fontSize: 13, lineHeight: 18 },
  list: { gap: spacing.s },
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.s,
    padding: spacing.m,
    borderRadius: 14,
    borderWidth: StyleSheet.hairlineWidth,
  },
  rowText: { flex: 1, gap: spacing.xs },
  rowTop: { justifyContent: 'space-between', alignItems: 'center' },
  rowTitle: { fontSize: 16, fontWeight: '600', flex: 1 },
  difficulty: { fontSize: 10, letterSpacing: 1 },
  mark: { fontSize: 18, fontWeight: '700', width: 24, textAlign: 'center' },
});
