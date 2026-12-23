import { Stack, router, useLocalSearchParams } from 'expo-router';
import Head from 'expo-router/head';
import { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import type { Metadata } from 'expo-router/server';

import { AREAS, AREA_BY_ID, type AreaId } from '@/data/areas';
import { chaptersInArea, isFreeQuestion, questionsInArea, type ChapterQuestions } from '@/data/bank';
import { courseFor, lessonFor } from '@/data/courses';
import type { Question } from '@/data/types';
import { useEntitlement } from '@/pro/entitlements';
import { lessonKey, quizPassMark, useProgress, type Progress } from '@/store/progress';
import { display, spacing, usePalette } from '@/theme';
import { Badge, Button, Card, Chip, Heading, Meta, ProgressBar, Row, Screen } from '@/ui';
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
  const course = courseFor(area.id);
  const passed = chapters.filter((c) => progress.courses[area.id]?.quizzes[c.chapter.id]?.passedAt).length;
  // Where the course continues: the first chapter whose lesson, practice or quiz is still to do.
  const resumeChapter = chapters.find((c) => {
    const lessonDone = !lessonFor(area.id, c.chapter.id) || progress.lessons[lessonKey(area.id, c.chapter.id)]?.done;
    const quizDone = !!progress.courses[area.id]?.quizzes[c.chapter.id]?.passedAt;
    return !(lessonDone && quizDone);
  });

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
          {course && <Badge label="COURSE" />}
          <Meta>
            {chapters.length} chapters · {questions.length} questions
            {pro ? '' : ` · ${openIds.length} free`}
            {' · '}
            {area.range[0]} to {area.range[1]} on the real exam
            {answered ? ` · ${correct} of ${answered} right` : ''}
          </Meta>
          {course ? (
            <>
              <Meta>
                Each chapter is a short lesson, practice from easy to hard, and a quiz that ticks it off.
                {passed ? ` ${passed} of ${chapters.length} chapters passed.` : ''}
              </Meta>
              <ProgressBar value={chapters.length ? passed / chapters.length : 0} color={palette.correct} />
            </>
          ) : (
            <ProgressBar value={openIds.length ? answered / openIds.length : 0} />
          )}
          {course && resumeChapter && (
            <Button
              title={
                passed === 0 && !progress.lessons[lessonKey(area.id, resumeChapter.chapter.id)]
                  ? `Start chapter 1: ${resumeChapter.chapter.title}`
                  : `Continue chapter ${resumeChapter.chapter.number}: ${resumeChapter.chapter.title}`
              }
              onPress={() => {
                const lessonDone = progress.lessons[lessonKey(area.id, resumeChapter.chapter.id)]?.done;
                const lesson = lessonFor(area.id, resumeChapter.chapter.id);
                if (lesson && !lessonDone) {
                  router.push({ pathname: '/lesson/[area]/[chapter]', params: { area: area.id, chapter: resumeChapter.chapter.id } });
                  return;
                }
                const todo = resumeChapter.questions.find((q) => open(q) && !progress.answers[q.id]);
                if (todo) router.push({ pathname: '/question/[id]', params: { id: todo.id, mode: 'chapter' } });
                else router.push({ pathname: '/quiz/[area]/[chapter]', params: { area: area.id, chapter: resumeChapter.chapter.id } });
              }}
            />
          )}
          {course && !resumeChapter && <Meta>Every chapter passed. The midterm and the final are coming next.</Meta>}
          {!course && nextQuestion && nextChapter && (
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
          <ChapterSection
            key={entry.chapter.id}
            entry={entry}
            progress={progress}
            pro={pro}
            matches={matches}
            course={!!course}
          />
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
  course,
}: {
  entry: ChapterQuestions;
  progress: Progress;
  pro: boolean;
  matches: (q: Question) => boolean;
  course: boolean;
}) {
  const palette = usePalette();
  const { chapter, questions } = entry;
  const done = questions.filter((q) => progress.answers[q.id]).length;
  const right = questions.filter((q) => progress.answers[q.id]?.correct).length;
  const locked = questions.filter((q) => !pro && !isFreeQuestion(q.id)).length;
  const lesson = lessonFor(chapter.area, chapter.id);
  const lessonRecord = progress.lessons[lessonKey(chapter.area, chapter.id)];
  const quiz = progress.courses[chapter.area]?.quizzes[chapter.id];
  const quizPassed = !!quiz?.passedAt;
  const openCount = questions.length - locked;
  const firstOpen = questions.find((q) => pro || isFreeQuestion(q.id));
  const firstTodo = questions.find((q) => (pro || isFreeQuestion(q.id)) && !progress.answers[q.id]);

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
        <Text style={[styles.chapterDone, { color: (course ? quizPassed : done === questions.length) ? palette.correct : palette.muted }]}>
          {course ? (quizPassed ? '✓ passed' : quiz ? `best ${quiz.best}/${quiz.of}` : '') : `${done}/${questions.length}`}
        </Text>
      </Row>
      <ProgressBar
        value={questions.length ? done / questions.length : 0}
        color={done && right / done >= 0.7 ? palette.correct : palette.accent}
        style={styles.chapterBar}
      />
      {course && (
        <View style={styles.list}>
          <StepRow
            number="1"
            title={lesson ? `Lesson · about ${lesson.minutes} min` : 'Lesson'}
            detail={
              lesson
                ? lessonRecord?.done
                  ? 'Done. Read it again any time.'
                  : lessonRecord
                    ? `Started · step ${lessonRecord.step} of ${lessonRecord.total}`
                    : lesson.goal
                : 'Being written. The practice and quiz below work already.'
            }
            done={!!lessonRecord?.done}
            onPress={
              lesson ? () => router.push({ pathname: '/lesson/[area]/[chapter]', params: { area: chapter.area, chapter: chapter.id } }) : undefined
            }
          />
          <StepRow
            number="2"
            title={`Practice · ${questions.length} questions, easy to hard`}
            detail={
              openCount === 0
                ? 'Pro question set'
                : done
                  ? `${right} of ${done} right so far${done < openCount ? `, ${openCount - done} to go` : ''}`
                  : 'Each one explained; the ones you miss come back in review.'
            }
            done={openCount > 0 && done >= openCount}
            onPress={
              firstOpen
                ? () => router.push({ pathname: '/question/[id]', params: { id: (firstTodo ?? firstOpen).id, mode: 'chapter' } })
                : () => router.push('/pro')
            }
          />
          <StepRow
            number="3"
            title="Chapter quiz"
            detail={
              quizPassed
                ? `Passed with ${quiz?.best} of ${quiz?.of}.`
                : quiz
                  ? `Best so far ${quiz.best} of ${quiz.of}; ${quizPassMark(quiz.of)} passes.`
                  : openCount === 0
                    ? 'Pro'
                    : 'A few questions from this chapter; at most one wrong passes.'
            }
            done={quizPassed}
            onPress={
              openCount > 0
                ? () => router.push({ pathname: '/quiz/[area]/[chapter]', params: { area: chapter.area, chapter: chapter.id } })
                : () => router.push('/pro')
            }
          />
        </View>
      )}
      {course && <Meta style={styles.listLabel}>The questions</Meta>}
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

function StepRow({
  number,
  title,
  detail,
  done,
  onPress,
}: {
  number: string;
  title: string;
  detail: string;
  done: boolean;
  onPress?: () => void;
}) {
  const palette = usePalette();
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ disabled: !onPress }}
      disabled={!onPress}
      onPress={onPress}
      style={({ pressed }) => [
        styles.step,
        { backgroundColor: palette.card, borderColor: done ? palette.correct : palette.border, opacity: pressed ? 0.7 : onPress ? 1 : 0.6 },
      ]}
    >
      <View style={[styles.stepMark, { backgroundColor: done ? palette.correct : palette.accentSoft }]}>
        <Text style={[styles.stepMarkText, { color: done ? palette.onAccent : palette.accent }]}>{done ? '✓' : number}</Text>
      </View>
      <View style={styles.flex}>
        <Text style={[styles.stepTitle, { color: palette.text }]}>{title}</Text>
        <Meta>{detail}</Meta>
      </View>
      {onPress && <Text style={[styles.chevron, { color: palette.muted }]}>›</Text>}
    </Pressable>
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
  listLabel: { marginTop: spacing.xs },
  step: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.m,
    padding: spacing.m,
    borderRadius: 14,
    borderWidth: 1.5,
  },
  stepMark: { width: 30, height: 30, borderRadius: 15, alignItems: 'center', justifyContent: 'center' },
  stepMarkText: { ...display('700'), fontSize: 14 },
  stepTitle: { fontSize: 16, fontWeight: '600' },
  chevron: { fontSize: 22 },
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
