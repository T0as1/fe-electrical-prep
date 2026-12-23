import { Stack, router, useLocalSearchParams } from 'expo-router';
import Head from 'expo-router/head';
import { useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import type { Metadata } from 'expo-router/server';

import { AREA_BY_ID } from '@/data/areas';
import { QUESTIONS, isFreeQuestion, questionById, questionsInArea } from '@/data/bank';
import type { Question } from '@/data/types';
import { XpToast, buzz } from '@/game/Feedback';
import { Robot } from '@/game/Robot';
import { levelForXp, stageForLevel } from '@/game/rules';
import { useEntitlement } from '@/pro/entitlements';
import { equippedCosmetics, recordAnswer, useProgress, type Gain } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { Badge, Button, Card, Meta, Row, Screen } from '@/ui';
import { Figure } from '@/ui/Figure';
import { LETTERS, Options } from '@/ui/Options';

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
  const { id, picked: pickedParam } = useLocalSearchParams<{ id: string; picked?: string }>();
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
  return <QuestionView key={`${question.id}:${pickedParam ?? ''}`} question={question} reviewPick={reviewPick} />;
}

function QuestionView({ question, reviewPick }: { question: Question; reviewPick: number | null }) {
  const palette = usePalette();
  const { pro } = useEntitlement();
  const progress = useProgress();
  const [picked, setPicked] = useState<number | null>(reviewPick);
  const [gain, setGain] = useState<Gain | null>(null);

  const area = AREA_BY_ID[question.area];
  const siblings = questionsInArea(question.area);
  const position = siblings.findIndex((q) => q.id === question.id);
  const locked = !pro && !isFreeQuestion(question.id);
  const next = siblings.slice(position + 1).find((q) => pro || isFreeQuestion(q.id));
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
    router.replace({ pathname: '/question/[id]', params: { id: next.id } });
  };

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
        <Text style={[styles.stem, { color: palette.text }]}>{question.stem}</Text>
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
            <Text style={[styles.body, { color: palette.text }]}>{question.explanation}</Text>
            <Meta>Reference Handbook: {question.handbook}</Meta>
          </Card>
        )}

        {answered && !reviewing && next && <Button title="Next question" onPress={goNext} />}
        {answered && !reviewing && !next && (
          <View style={styles.doneBox}>
            <Meta style={styles.done}>That was the last open question in this area.</Meta>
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
  verdict: { fontSize: 16, fontWeight: '700' },
  body: { fontSize: 15, lineHeight: 23 },
  doneBox: { gap: spacing.s },
  done: { textAlign: 'center' },
});
