import { Stack, router, useLocalSearchParams } from 'expo-router';
import Head from 'expo-router/head';
import { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import type { Metadata } from 'expo-router/server';

import { AREAS, AREA_BY_ID, type AreaId } from '@/data/areas';
import { isFreeQuestion, questionsInArea } from '@/data/bank';
import { useEntitlement } from '@/pro/entitlements';
import { useProgress } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { Button, Card, Chip, Heading, Meta, Row, Screen } from '@/ui';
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
    description: `Original ${area.name} practice questions for the FE Electrical and Computer exam, with worked explanations. ${area.range[0]} to ${area.range[1]} questions on the real exam come from this area.`,
  };
}

export default function AreaScreen() {
  const palette = usePalette();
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
  const openIds = questions.filter((q) => pro || isFreeQuestion(q.id)).map((q) => q.id);
  const answered = openIds.filter((qid) => progress.answers[qid]).length;
  const correct = openIds.filter((qid) => progress.answers[qid]?.correct).length;
  const nextUnanswered = openIds.find((qid) => !progress.answers[qid]) ?? openIds[0];
  const status = (qid: string): Filter => {
    const a = progress.answers[qid];
    return a ? (a.correct ? 'right' : 'wrong') : 'todo';
  };
  const counts = { all: questions.length, todo: 0, wrong: 0, right: 0 };
  for (const q of questions) counts[status(q.id)] += 1;
  const shown = filter === 'all' ? questions : questions.filter((q) => status(q.id) === filter);
  const firstShown = shown.find((q) => pro || isFreeQuestion(q.id));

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
            {area.range[0]} to {area.range[1]} questions on the real exam · {questions.length} here
            {pro ? '' : ` · ${openIds.length} free`}
            {answered ? ` · ${correct} of ${answered} right` : ''}
          </Meta>
          {nextUnanswered && (
            <Button
              title={answered === 0 ? 'Start practising' : answered < openIds.length ? 'Continue' : 'Practise again'}
              onPress={() =>
                router.push({
                  pathname: '/question/[id]',
                  params: { id: nextUnanswered },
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
        {shown.length === 0 && (
          <Meta style={styles.empty}>
            {filter === 'wrong'
              ? 'Nothing wrong here yet.'
              : filter === 'todo'
                ? 'All done in this area.'
                : 'Nothing right yet.'}
          </Meta>
        )}

        <View style={styles.list}>
          {shown.map((item) => {
            const index = questions.indexOf(item);
            const locked = !pro && !isFreeQuestion(item.id);
            const answer = progress.answers[item.id];
            const mark = locked ? '🔒' : answer ? (answer.correct ? '✓' : '✗') : '';
            const markColor = answer ? (answer.correct ? palette.correct : palette.wrong) : palette.muted;
            return (
              <Pressable
                key={item.id}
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
                  <Text style={[styles.rowTitle, { color: locked ? palette.muted : palette.text }]}>
                    {index + 1}. {item.topic}
                  </Text>
                  <RichText style={[styles.stemPreview, { color: palette.muted }]} numberOfLines={locked ? 1 : 2}>
                    {locked ? 'Pro question' : item.stem}
                  </RichText>
                </View>
                <Text style={[styles.mark, { color: markColor }]}>{mark}</Text>
              </Pressable>
            );
          })}
        </View>
      </Screen>
    </>
  );
}

const styles = StyleSheet.create({
  filters: { flexWrap: 'wrap' },
  empty: { textAlign: 'center', paddingVertical: spacing.m },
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
  rowTitle: { fontSize: 16, fontWeight: '600', textTransform: 'capitalize' },
  mark: { fontSize: 18, fontWeight: '700', width: 24, textAlign: 'center' },
});
