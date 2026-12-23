import { Stack, router, useLocalSearchParams } from 'expo-router';
import Head from 'expo-router/head';
import { useState } from 'react';
import { Platform, StyleSheet, Text } from 'react-native';

import type { Metadata } from 'expo-router/server';

import { AREA_BY_ID, type AreaId } from '@/data/areas';
import { CHAPTERS_BY_AREA, type Chapter } from '@/data/chapters';
import { chaptersInArea, isFreeQuestion } from '@/data/bank';
import { lessonFor } from '@/data/courses';
import type { Question } from '@/data/types';
import { XpToast, buzz } from '@/game/Feedback';
import { useEntitlement } from '@/pro/entitlements';
import { equippedCosmetics, quizPassMark, recordAnswer, recordQuiz, useProgress, type Gain, type Progress } from '@/store/progress';
import { display, usePalette } from '@/theme';
import { Badge, Button, Card, Heading, Kbd, Meta, ProgressBar, Row, Screen, TextLink } from '@/ui';
import { Figure } from '@/ui/Figure';
import { LETTERS, Options } from '@/ui/Options';
import { RichText } from '@/ui/RichText';
import { Stem } from '@/ui/Stem';
import { useKeys } from '@/ui/useKeys';

const QUIZ_SIZE = 5;

/** One pre-rendered page per chapter on the web. */
export function generateStaticParams(): { area: string; chapter: string }[] {
  const out: { area: string; chapter: string }[] = [];
  for (const [area, chapters] of Object.entries(CHAPTERS_BY_AREA)) {
    for (const c of chapters) out.push({ area, chapter: c.id });
  }
  return out;
}

export function generateMetadata(_request: undefined, params: Record<string, string | string[]>): Metadata {
  const area = AREA_BY_ID[String(params.area) as AreaId];
  const chapter = area && CHAPTERS_BY_AREA[area.id].find((c) => c.id === String(params.chapter));
  if (!area || !chapter) return { title: 'FE Electrical Exam Prep' };
  return {
    title: `Chapter quiz: ${chapter.title} · ${area.name} · FE Electrical Exam Prep`,
    description: `A ${QUIZ_SIZE}-question quiz on ${chapter.title.toLowerCase()} for the FE Electrical and Computer exam.`,
  };
}

/** The quiz's questions: the chapter's open questions, unanswered ones first, then the least recently answered, shuffled a little. */
function drawQuiz(area: AreaId, chapterId: string, progress: Progress, pro: boolean): Question[] {
  const entry = chaptersInArea(area).find((c) => c.chapter.id === chapterId);
  if (!entry) return [];
  const open = entry.questions.filter((q) => pro || isFreeQuestion(q.id));
  const ranked = open
    .map((q) => ({ q, at: progress.answers[q.id]?.at ?? '', r: Math.random() }))
    .sort((a, b) => (a.at === b.at ? a.r - b.r : a.at < b.at ? -1 : 1));
  const chosen = ranked.slice(0, QUIZ_SIZE).map((x) => x.q);
  // Shuffle the chosen few so the order is not "unanswered first" every time.
  for (let i = chosen.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [chosen[i], chosen[j]] = [chosen[j], chosen[i]];
  }
  return chosen;
}

/**
 * The chapter quiz: a handful of questions, one at a time, with feedback
 * after each. At most one wrong passes a short quiz. A fail points back to
 * the lesson rather than just saying no.
 */
export default function QuizScreen() {
  const { area: areaParam, chapter: chapterParam } = useLocalSearchParams<{ area: string; chapter: string }>();
  const area = AREA_BY_ID[areaParam as AreaId];
  const chapter = area ? CHAPTERS_BY_AREA[area.id].find((c) => c.id === chapterParam) : undefined;
  if (!area || !chapter) {
    return (
      <Screen>
        <Meta>Unknown chapter.</Meta>
      </Screen>
    );
  }
  return <QuizView key={`${area.id}/${chapter.id}`} areaId={area.id} chapter={chapter} />;
}

function QuizView({ areaId, chapter }: { areaId: AreaId; chapter: Chapter }) {
  const palette = usePalette();
  const progress = useProgress();
  const { pro } = useEntitlement();
  const [questions] = useState(() => drawQuiz(areaId, chapter.id, progress, pro));
  const [index, setIndex] = useState(0);
  const [picked, setPicked] = useState<number | null>(null);
  const [score, setScore] = useState(0);
  const [result, setResult] = useState<{ passed: boolean; gain: Gain | null } | null>(null);
  const [missed, setMissed] = useState<Question[]>([]);
  const areaName = AREA_BY_ID[areaId].name;
  const hasLesson = !!lessonFor(areaId, chapter.id);
  const question = questions[index];
  const passMark = quizPassMark(questions.length);

  const choose = (i: 0 | 1 | 2 | 3) => {
    if (!question || picked !== null) return;
    const correct = i === question.answer;
    buzz(correct ? 'correct' : 'wrong');
    setPicked(i);
    recordAnswer(question.id, i);
    if (correct) setScore((s) => s + 1);
    else setMissed((m) => [...m, question]);
  };
  const next = () => {
    if (picked === null) return;
    if (index + 1 < questions.length) {
      setIndex(index + 1);
      setPicked(null);
    } else {
      setResult(recordQuiz(areaId, chapter.id, score, questions.length));
    }
  };
  const canPick = !!question && picked === null && !result;
  useKeys({
    a: canPick ? () => choose(0) : undefined,
    b: canPick ? () => choose(1) : undefined,
    c: canPick ? () => choose(2) : undefined,
    d: canPick ? () => choose(3) : undefined,
    '1': canPick ? () => choose(0) : undefined,
    '2': canPick ? () => choose(1) : undefined,
    '3': canPick ? () => choose(2) : undefined,
    '4': canPick ? () => choose(3) : undefined,
    enter: picked !== null && !result ? next : undefined,
    arrowright: picked !== null && !result ? next : undefined,
  });

  const title = `Chapter ${chapter.number} · Quiz`;
  const head = (
    <Head>
      <title>{`Chapter quiz: ${chapter.title} · ${areaName} · FE Electrical Exam Prep`}</title>
    </Head>
  );

  if (questions.length === 0) {
    return (
      <>
        {head}
        <Stack.Screen options={{ title }} />
        <Screen>
          <Card>
            <Badge label="PRO" />
            <Heading>This quiz is part of Pro.</Heading>
            <Meta>{"Pro opens every chapter's practice and quiz, the midterm and the final."}</Meta>
            <Button title="See Pro" onPress={() => router.push('/pro')} />
          </Card>
        </Screen>
      </>
    );
  }

  if (result) {
    const topics = Array.from(new Set(missed.map((q) => q.topic)));
    return (
      <>
        {head}
        <Stack.Screen options={{ title }} />
        <Screen>
          <Card style={{ borderColor: result.passed ? palette.correct : palette.warn }}>
            <Text style={[styles.score, { color: result.passed ? palette.correct : palette.warn }]}>
              {score} of {questions.length}
            </Text>
            <Heading>{result.passed ? `Chapter ${chapter.number} passed` : 'Not yet, and that is fine'}</Heading>
            {result.gain && (
              <XpToast gain={result.gain} correct robotName={progress.robotName} cosmetics={equippedCosmetics(progress)} />
            )}
            <Meta>
              {result.passed
                ? `${chapter.title} is ticked off. The questions you missed come back in your Review queue, so nothing slips.`
                : `${passMark} of ${questions.length} passes. Have another look at ${topics.length ? topics.join(', ') : 'the lesson'}, then try again; every attempt draws fresh questions where it can.`}
            </Meta>
            {!result.passed && hasLesson && (
              <Button
                title="Reread the lesson"
                onPress={() => router.replace({ pathname: '/lesson/[area]/[chapter]', params: { area: areaId, chapter: chapter.id } })}
              />
            )}
            {!result.passed && (
              <Button
                title="Try the quiz again"
                kind={hasLesson ? 'secondary' : 'primary'}
                onPress={() => router.replace({ pathname: '/quiz/[area]/[chapter]', params: { area: areaId, chapter: chapter.id } })}
              />
            )}
            <Button
              title="Back to the course"
              kind={result.passed ? 'primary' : 'secondary'}
              onPress={() => router.dismissTo({ pathname: '/area/[id]', params: { id: areaId } })}
            />
          </Card>
        </Screen>
      </>
    );
  }

  return (
    <>
      {head}
      <Stack.Screen options={{ title }} />
      <Screen>
        <Row style={styles.top}>
          <ProgressBar value={index / questions.length} style={styles.flex} />
          <Meta>
            {index + 1} of {questions.length}
          </Meta>
        </Row>
        <Meta>
          {chapter.title} · <Text style={styles.topic}>{question.topic}</Text>
        </Meta>
        <Stem text={question.stem} style={[styles.stem, { color: palette.text }]} />
        {question.figure && <Figure figure={question.figure} />}
        <Options
          options={question.options}
          answer={question.answer}
          picked={picked}
          reveal={picked !== null}
          onPick={choose}
          disabled={picked !== null}
        />
        {picked !== null && (
          <Card>
            <Text style={[styles.verdict, { color: picked === question.answer ? palette.correct : palette.wrong }]}>
              {picked === question.answer ? 'Correct.' : `Not quite. The answer is ${LETTERS[question.answer]}.`}
            </Text>
            <RichText style={[styles.explanation, { color: palette.text }]}>{question.explanation}</RichText>
          </Card>
        )}
        {picked !== null && (
          <Button title={index + 1 < questions.length ? 'Next question' : 'See my score'} onPress={next} />
        )}
        {Platform.OS === 'web' && (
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
        <TextLink label="Leave the quiz" onPress={() => router.back()} />
      </Screen>
    </>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  top: { alignItems: 'center' },
  topic: { textTransform: 'capitalize' },
  stem: { fontSize: 19, lineHeight: 28 },
  score: { ...display('700'), fontSize: 40, lineHeight: 46 },
  verdict: { ...display('700'), fontSize: 16 },
  explanation: { fontSize: 15, lineHeight: 22 },
  keys: { justifyContent: 'center', flexWrap: 'wrap' },
});
