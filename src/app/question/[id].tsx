import { Stack, router, useLocalSearchParams } from 'expo-router';
import Head from 'expo-router/head';
import { useState } from 'react';
import { Linking, Platform, StyleSheet, Text, View } from 'react-native';

import type { Metadata } from 'expo-router/server';

import { AREA_BY_ID } from '@/data/areas';
import { QUESTIONS, isFreeQuestion, questionById, questionsInArea } from '@/data/bank';
import type { Question } from '@/data/types';
import { XpToast, buzz } from '@/game/Feedback';
import { Robot } from '@/game/Robot';
import { levelForXp, stageForLevel } from '@/game/rules';
import { useEntitlement } from '@/pro/entitlements';
import { equippedCosmetics, recordAnswer, useProgress, type Gain } from '@/store/progress';
import { display, spacing, usePalette } from '@/theme';
import { Badge, Button, Card, Kbd, Meta, Row, Screen, TextLink } from '@/ui';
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
  return (
    <QuestionView
      key={`${question.id}:${pickedParam ?? ''}`}
      question={question}
      reviewPick={reviewPick}
      wrongOnly={mode === 'wrong'}
    />
  );
}

function QuestionView({
  question,
  reviewPick,
  wrongOnly,
}: {
  question: Question;
  reviewPick: number | null;
  /** Opened from an area's "wrong" filter: Next moves to the next question answered wrong before. */
  wrongOnly: boolean;
}) {
  const palette = usePalette();
  const { pro } = useEntitlement();
  const progress = useProgress();
  const [picked, setPicked] = useState<number | null>(reviewPick);
  const [gain, setGain] = useState<Gain | null>(null);

  const area = AREA_BY_ID[question.area];
  const siblings = questionsInArea(question.area);
  const position = siblings.findIndex((q) => q.id === question.id);
  const locked = !pro && !isFreeQuestion(question.id);
  const next = siblings
    .slice(position + 1)
    .find((q) => (pro || isFreeQuestion(q.id)) && (!wrongOnly || progress.answers[q.id]?.correct === false));
  const reviewing = reviewPick !== null;
  const answered = picked !== null;
  const previous = progress.answers[question.id];

  const choose = (index: 0 | 1 | 2 | 3) => {
    setPicked(index);
    const correct = index === question.answer;
    buzz(correct ? 'correct' : 'wrong');
    setGain(recordAnswer(question.id, index));
  };
  const cosmetics = equippedCosmetics(progress);
  const stage = stageForLevel(levelForXp(progress.xp));

  const goNext = () => {
    if (!next) return;
    setPicked(null);
    router.replace({
      pathname: '/question/[id]',
      params: wrongOnly ? { id: next.id, mode: 'wrong' } : { id: next.id },
    });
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

  const title = `Question ${position + 1} of ${siblings.length}`;
  const blankInExam = reviewing && picked === -1;

  return (
    <>
      <Head>
        <title>{`${area.name}: ${question.topic} · FE Electrical Exam Prep`}</title>
      </Head>
      <Stack.Screen options={{ title }} />
      <Screen>
        <Row style={styles.topRow}>
          <Meta style={styles.flex}>
            {area.name} · <Text style={styles.topic}>{question.topic}</Text> · {question.id}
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
              </Meta>
              <TextLink label="Report a problem" onPress={() => Linking.openURL(reportUrl(question))} />
            </Row>
          </Card>
        )}

        {answered && !reviewing && next && (
          <Button title={wrongOnly ? 'Next wrong one' : 'Next question'} onPress={goNext} />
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
        {answered && !reviewing && !next && (
          <View style={styles.doneBox}>
            <Meta style={styles.done}>
              {wrongOnly
                ? 'That was the last one you had wrong here.'
                : 'That was the last open question in this area.'}
            </Meta>
            <Button title="Back to areas" kind="secondary" onPress={() => router.dismissTo('/')} />
          </View>
        )}
        {reviewing && <Button title="Back to results" kind="secondary" onPress={() => router.back()} />}
      </Screen>
    </>
  );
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
