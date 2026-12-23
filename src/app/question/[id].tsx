import { Stack, router, useLocalSearchParams } from 'expo-router';
import Head from 'expo-router/head';
import { useState } from 'react';
import { Linking, Platform, StyleSheet, Text, View } from 'react-native';

import type { Metadata } from 'expo-router/server';

import { AREA_BY_ID } from '@/data/areas';
import { QUESTIONS, chapterOf, isFreeQuestion, questionById, questionsInArea } from '@/data/bank';
import type { Question } from '@/data/types';
import { XpToast, buzz } from '@/game/Feedback';
import { Robot } from '@/game/Robot';
import { levelForXp, stageForLevel } from '@/game/rules';
import { useEntitlement } from '@/pro/entitlements';
import { equippedCosmetics, recordAnswer, useProgress, type Gain } from '@/store/progress';
import { clearQueue, queuePosition, useQueue, type Queue } from '@/store/queue';
import { display, spacing, usePalette } from '@/theme';
import { Badge, Button, Card, Heading, Kbd, Meta, Row, Screen, TextLink } from '@/ui';
import { Figure } from '@/ui/Figure';
import { LETTERS, Options } from '@/ui/Options';
import { RichText } from '@/ui/RichText';
import { Stem } from '@/ui/Stem';
import { useKeys } from '@/ui/useKeys';

/** A prefilled GitHub issue for a question someone thinks is wrong. */
export function reportUrl(question: Question): string {
  const title = encodeURIComponent(`Question ${question.id}: `);
  const body = encodeURIComponent(
    `Question: https://t0as1.github.io/fe-electrical-prep/question/${question.id}\n\nWhat looks wrong (the answer, the explanation, a figure, a typo)?\n\n`,
  );
  return `https://github.com/T0as1/fe-electrical-prep/issues/new?title=${title}&body=${body}&labels=question`;
}

/**
 * One question in practice. Pick an option and the explanation appears; the
 * answer is saved to progress. With `?picked=N` (from an exam's results) the
 * screen opens already revealed, showing what was picked in the exam, and
 * does not change progress.
 */
/** One pre-rendered page per question on the web. */
export function generateStaticParams(): { id: string }[] {
  return QUESTIONS.map((q) => ({ id: q.id }));
}

export function generateMetadata(_request: undefined, params: Record<string, string | string[]>): Metadata {
  const q = questionById(String(params.id));
  if (!q) return { title: 'FE Electrical Exam Prep' };
  const area = AREA_BY_ID[q.area];
  return {
    title: `${area.name}: ${q.topic} · FE Electrical Exam Prep`,
    description: q.stem.length > 150 ? `${q.stem.slice(0, 147)}…` : q.stem,
  };
}

export default function QuestionScreen() {
  const { id, picked: pickedParam, mode } = useLocalSearchParams<{ id: string; picked?: string; mode?: string }>();
  const question = questionById(id);
  if (!question) {
    return (
      <Screen>
        <Meta>Unknown question.</Meta>
      </Screen>
    );
  }
  // Keyed on the question and the review pick, so moving to the next question starts with a clean slate.
  const reviewPick = pickedParam === undefined ? null : pickedParam === '' ? -1 : Number(pickedParam);
  const flow: Flow = mode === 'wrong' ? 'wrong' : mode === 'queue' ? 'queue' : mode === 'chapter' ? 'chapter' : 'area';
  return (
    <QuestionView key={`${question.id}:${pickedParam ?? ''}`} question={question} reviewPick={reviewPick} flow={flow} />
  );
}

/**
 * How "Next" moves on: through the area in order, through the questions of
 * the area answered wrong before, or through a session queue (today's mix or
 * spaced review).
 */
type Flow = 'area' | 'wrong' | 'queue' | 'chapter';

/** Questions in a chapter quiz (kept in step with the quiz screen). */
const QUIZ_SIZE = 5;

/** Exam pace, for comparison: 5 h 20 min for 110 questions. */
const EXAM_SECONDS_PER_QUESTION = Math.round((5 * 3600 + 20 * 60) / 110);

/** Seconds elapsed since a timestamp; kept out of the component so the render stays pure. */
function secondsSince(startedAt: number): number {
  return (Date.now() - startedAt) / 1000;
}

function clock(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.round(seconds % 60);
  return `${m}:${String(s).padStart(2, '0')}`;
}

function QuestionView({ question, reviewPick, flow }: { question: Question; reviewPick: number | null; flow: Flow }) {
  const palette = usePalette();
  const { pro } = useEntitlement();
  const progress = useProgress();
  const queue = useQueue();
  const [picked, setPicked] = useState<number | null>(reviewPick);
  const [gain, setGain] = useState<Gain | null>(null);
  const [startedAt] = useState(() => Date.now());
  const [secs, setSecs] = useState<number | null>(null);

  const area = AREA_BY_ID[question.area];
  const siblings = questionsInArea(question.area);
  const position = siblings.findIndex((q) => q.id === question.id);
  const place = chapterOf(question);
  const locked = !pro && !isFreeQuestion(question.id);
  const open = (q: Question) => pro || isFreeQuestion(q.id);
  const inQueue = flow === 'queue' ? queuePosition(queue, question.id) : null;
  const next =
    flow === 'queue'
      ? inQueue && queue
        ? queue.ids
            .slice(inQueue.index + 1)
            .map((qid) => questionById(qid))
            .find((q): q is Question => !!q && open(q))
        : undefined
      : siblings
          .slice(position + 1)
          .filter((q) => flow !== 'chapter' || chapterOf(q)?.chapter.id === place?.chapter.id)
          .find((q) => open(q) && (flow !== 'wrong' || progress.answers[q.id]?.correct === false));
  const reviewing = reviewPick !== null;
  const answered = picked !== null;
  const previous = progress.answers[question.id];
  const nextPlace = next && flow === 'area' ? chapterOf(next) : undefined;
  const chapterPractice = flow === 'chapter' && place ? place : null;
  const startsNewChapter = !!nextPlace && !!place && nextPlace.chapter.id !== place.chapter.id;

  const choose = (index: 0 | 1 | 2 | 3) => {
    setPicked(index);
    const correct = index === question.answer;
    buzz(correct ? 'correct' : 'wrong');
    const taken = secondsSince(startedAt);
    setSecs(taken);
    setGain(recordAnswer(question.id, index, taken));
  };
  const cosmetics = equippedCosmetics(progress);
  const stage = stageForLevel(levelForXp(progress.xp));

  const goNext = () => {
    if (!next) return;
    setPicked(null);
    router.replace({
      pathname: '/question/[id]',
      params: flow === 'area' ? { id: next.id } : { id: next.id, mode: flow },
    });
  };
  const finishQueue = () => {
    clearQueue();
    router.dismissTo('/');
  };

  // Web keyboard shortcuts: A to D (or 1 to 4) answer, Enter or the right arrow moves on.
  const canPick = !locked && !answered;
  const pickKey = (i: 0 | 1 | 2 | 3) => (canPick ? () => choose(i) : undefined);
  const nextKey = answered && !reviewing && next ? goNext : undefined;
  useKeys({
    a: pickKey(0),
    b: pickKey(1),
    c: pickKey(2),
    d: pickKey(3),
    '1': pickKey(0),
    '2': pickKey(1),
    '3': pickKey(2),
    '4': pickKey(3),
    enter: nextKey,
    arrowright: nextKey,
    n: nextKey,
  });

  if (locked) {
    return (
      <>
        <Stack.Screen options={{ title: area.name }} />
        <Screen>
          <Card>
            <Badge label="PRO" />
            <Text style={[styles.stem, { color: palette.text }]}>This question is part of Pro.</Text>
            <Meta>
              Pro opens all {siblings.length} questions in {area.name} and every other area, plus full-length mock
              exams.
            </Meta>
            <Button title="See Pro" onPress={() => router.push('/pro')} />
          </Card>
        </Screen>
      </>
    );
  }

  const title =
    inQueue && queue
      ? `${queue.title} · ${inQueue.index + 1} of ${inQueue.total}`
      : place
        ? `Chapter ${place.chapter.number}${flow === 'chapter' ? ' practice' : ''} · ${place.index + 1} of ${place.total}`
        : `Question ${position + 1} of ${siblings.length}`;
  const blankInExam = reviewing && picked === -1;
  const sessionScore = inQueue && queue ? queueScore(queue, progress.answers) : null;

  return (
    <>
      <Head>
        <title>{`${area.name}: ${question.topic} · FE Electrical Exam Prep`}</title>
      </Head>
      <Stack.Screen options={{ title }} />
      <Screen>
        <Row style={styles.topRow}>
          <Meta style={styles.flex}>
            {area.name}
            {place ? ` · Chapter ${place.chapter.number}: ${place.chapter.title}` : ''} ·{' '}
            <Text style={styles.topic}>{question.topic}</Text> · {question.id}
          </Meta>
          {reviewing && <Badge label="EXAM REVIEW" color={palette.warn} />}
          {!reviewing && previous && !answered && (
            <Badge
              label={previous.correct ? 'ANSWERED RIGHT BEFORE' : 'ANSWERED WRONG BEFORE'}
              color={previous.correct ? palette.correct : palette.wrong}
            />
          )}
        </Row>
        <Stem text={question.stem} style={[styles.stem, { color: palette.text }]} />
        {question.figure && <Figure figure={question.figure} />}

        <Options
          options={question.options}
          answer={question.answer}
          picked={answered && picked >= 0 ? picked : null}
          reveal={answered}
          onPick={choose}
          disabled={answered}
        />

        {answered && gain && !reviewing && (
          <XpToast
            gain={gain}
            correct={picked === question.answer}
            robotName={progress.robotName}
            cosmetics={cosmetics}
          />
        )}

        {answered && (
          <Card>
            <Row>
              {!reviewing && (
                <Robot
                  stage={stage}
                  cosmetics={cosmetics}
                  size={44}
                  mood={picked === question.answer ? 'happy' : 'sad'}
                  animate={false}
                />
              )}
              <Text
                style={[
                  styles.verdict,
                  styles.flex,
                  { color: picked === question.answer ? palette.correct : blankInExam ? palette.warn : palette.wrong },
                ]}
              >
                {picked === question.answer
                  ? 'Correct.'
                  : blankInExam
                    ? `Left blank in the exam. The answer is ${LETTERS[question.answer]}.`
                    : `Not quite. The answer is ${LETTERS[question.answer]}.`}
              </Text>
            </Row>
            <RichText style={[styles.body, { color: palette.text }]}>{question.explanation}</RichText>
            <Meta>Reference Handbook: {question.handbook}</Meta>
            <Row style={styles.reportRow}>
              <Meta style={styles.flex}>
                Difficulty {'●'.repeat(question.difficulty)}
                {'○'.repeat(3 - question.difficulty)}
                {secs !== null && secs >= 1
                  ? ` · ${clock(secs)} taken, exam pace is ${clock(EXAM_SECONDS_PER_QUESTION)} a question`
                  : ''}
              </Meta>
              <TextLink label="Report a problem" onPress={() => Linking.openURL(reportUrl(question))} />
            </Row>
          </Card>
        )}

        {answered && !reviewing && next && (
          <Button
            title={
              flow === 'wrong'
                ? 'Next wrong one'
                : startsNewChapter && nextPlace
                  ? `Chapter ${place?.chapter.number} done · Next: ${nextPlace.chapter.title}`
                  : 'Next question'
            }
            onPress={goNext}
          />
        )}
        {Platform.OS === 'web' && !reviewing && (
          <Row style={styles.keys}>
            <Meta>Keys:</Meta>
            <Kbd>A</Kbd>
            <Kbd>B</Kbd>
            <Kbd>C</Kbd>
            <Kbd>D</Kbd>
            <Meta>answer ·</Meta>
            <Kbd>Enter</Kbd>
            <Meta>next</Meta>
          </Row>
        )}
        {answered && !reviewing && !next && flow === 'queue' && queue && (
          <Card>
            <Heading>{queue.title} done</Heading>
            <Meta>
              {sessionScore
                ? `${sessionScore.correct} of ${sessionScore.answered} right this session.`
                : 'Session complete.'}{' '}
              {queue.kind === 'review'
                ? 'Each one comes back in a few days: sooner if you missed it, later if you got it.'
                : 'Come back tomorrow for a fresh mix.'}
            </Meta>
            <Button title="Back home" onPress={finishQueue} />
          </Card>
        )}
        {answered && !reviewing && !next && chapterPractice && (
          <Card style={{ borderColor: palette.accent }}>
            <Heading>Chapter {chapterPractice.chapter.number} practice done</Heading>
            <Meta>Ready to tick the chapter off? The quiz is {QUIZ_SIZE} questions, and at most one wrong passes it.</Meta>
            <Button
              title="Take the chapter quiz"
              onPress={() =>
                router.replace({
                  pathname: '/quiz/[area]/[chapter]',
                  params: { area: question.area, chapter: chapterPractice.chapter.id },
                })
              }
            />
            <Button
              title="Back to the course"
              kind="secondary"
              onPress={() => router.dismissTo({ pathname: '/area/[id]', params: { id: question.area } })}
            />
          </Card>
        )}
        {answered && !reviewing && !next && flow !== 'queue' && !chapterPractice && (
          <View style={styles.doneBox}>
            <Meta style={styles.done}>
              {flow === 'wrong'
                ? 'That was the last one you had wrong here.'
                : 'That was the last open question in this area.'}
            </Meta>
            <Button title="Back to Learn" kind="secondary" onPress={() => router.dismissTo('/learn')} />
          </View>
        )}
        {reviewing && <Button title="Back to results" kind="secondary" onPress={() => router.back()} />}
      </Screen>
    </>
  );
}

/** Right and answered counts for the questions of a session, counting answers given since it started. */
function queueScore(queue: Queue, answers: Record<string, { correct: boolean; at: string }>) {
  let answered = 0;
  let correct = 0;
  for (const qid of queue.ids) {
    const a = answers[qid];
    if (a && a.at >= queue.startedAt) {
      answered += 1;
      if (a.correct) correct += 1;
    }
  }
  return { answered, correct };
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  topRow: { justifyContent: 'space-between', flexWrap: 'wrap' },
  topic: { textTransform: 'capitalize' },
  stem: { fontSize: 18, lineHeight: 27 },
  verdict: { fontSize: 16, ...display('700') },
  body: { fontSize: 15, lineHeight: 23 },
  reportRow: { justifyContent: 'space-between', marginTop: spacing.xs },
  keys: { justifyContent: 'center', flexWrap: 'wrap', gap: 6 },
  doneBox: { gap: spacing.s },
  done: { textAlign: 'center' },
});
