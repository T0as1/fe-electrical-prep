import { Stack, router, useLocalSearchParams } from 'expo-router';
import Head from 'expo-router/head';
import { useEffect, useRef, useState } from 'react';
import { Platform, ScrollView, StyleSheet, Text, View, type ScrollViewInstance } from 'react-native';

import type { Metadata } from 'expo-router/server';

import { AREA_BY_ID, type AreaId } from '@/data/areas';
import { chaptersInArea, isFreeQuestion } from '@/data/bank';
import { allLessons, chapterRecord, lessonFor } from '@/data/courses';
import type { CheckStep, ExampleStep, IdeaStep, Lesson, LessonStep, RecapStep, SimStep, StoryStep } from '@/data/lessons';
import { XpToast, buzz } from '@/game/Feedback';
import { VoltSays } from '@/learn/VoltSays';
import { SIMS } from '@/learn/sims';
import { play } from '@/learn/sound';
import { stopSpeaking } from '@/learn/speech';
import { useEntitlement } from '@/pro/entitlements';
import { completeLesson, equippedCosmetics, recordLessonStep, useProgress, type Gain } from '@/store/progress';
import { MAX_CONTENT_WIDTH, display, spacing, usePalette } from '@/theme';
import { Button, Card, Heading, Kbd, Meta, ProgressBar, Row, TextLink } from '@/ui';
import { Figure } from '@/ui/Figure';
import { LETTERS, Options } from '@/ui/Options';
import { RichText } from '@/ui/RichText';
import { useKeys } from '@/ui/useKeys';

/** One pre-rendered page per lesson on the web. */
export function generateStaticParams(): { area: string; chapter: string }[] {
  return allLessons();
}

export function generateMetadata(_request: undefined, params: Record<string, string | string[]>): Metadata {
  const area = AREA_BY_ID[String(params.area) as AreaId];
  const chapter = area && chapterRecord(area.id, String(params.chapter));
  if (!area || !chapter) return { title: 'FE Electrical Exam Prep' };
  return {
    title: `Lesson: ${chapter.title} · ${area.name} · FE Electrical Exam Prep`,
    description: `A short interactive lesson on ${chapter.title.toLowerCase()} for the FE Electrical and Computer exam: ideas, worked examples and quick checks, about ${lessonFor(area.id, chapter.id)?.minutes ?? 6} minutes.`,
  };
}

/**
 * A lesson, revealed one step at a time. Ideas and recaps just read; a check
 * must be answered before the lesson goes on; a worked example shows its
 * lines one by one so the student predicts each before seeing it. The
 * furthest step reached is recorded, so the beta shows where people stop.
 */
export default function LessonScreen() {
  const { area: areaParam, chapter: chapterParam } = useLocalSearchParams<{ area: string; chapter: string }>();
  const area = AREA_BY_ID[areaParam as AreaId];
  const lesson = area ? lessonFor(area.id, chapterParam) : undefined;
  const chapter = area ? chapterRecord(area.id, chapterParam) : undefined;
  if (!area || !lesson || !chapter) {
    return (
      <View style={styles.center}>
        <Meta>No lesson here yet.</Meta>
      </View>
    );
  }
  return <LessonView key={`${area.id}/${chapter.id}`} areaId={area.id} lesson={lesson} chapterTitle={chapter.title} chapterNumber={chapter.number} />;
}

type StepState = {
  /** Option picked on a check step. */
  pick?: number;
  /** Lines of a worked example shown so far. */
  lines?: number;
  hint?: boolean;
};

function stepDone(step: LessonStep, state: StepState | undefined): boolean {
  switch (step.kind) {
    case 'check':
      return state?.pick !== undefined;
    case 'example':
      return (state?.lines ?? 0) > step.lines.length;
    default:
      return true;
  }
}

function LessonView({
  areaId,
  lesson,
  chapterTitle,
  chapterNumber,
}: {
  areaId: AreaId;
  lesson: Lesson;
  chapterTitle: string;
  chapterNumber: number;
}) {
  const palette = usePalette();
  const progress = useProgress();
  const { pro } = useEntitlement();
  const scroll = useRef<ScrollViewInstance>(null);
  const total = lesson.steps.length;
  const [revealed, setRevealed] = useState(1);
  const [states, setStates] = useState<Record<number, StepState>>({});
  const [finished, setFinished] = useState(false);
  const [gain, setGain] = useState<Gain | null>(null);
  const areaName = AREA_BY_ID[areaId].name;
  const current = lesson.steps[revealed - 1];
  const currentDone = stepDone(current, states[revealed - 1]);
  const last = revealed >= total;

  // Keep the record of how far the student got, for the drop-off numbers.
  useEffect(() => {
    recordLessonStep(areaId, lesson.chapter, revealed, total);
  }, [areaId, lesson.chapter, revealed, total]);

  // Scroll to the newest step once it has rendered.
  useEffect(() => {
    const t = setTimeout(() => scroll.current?.scrollToEnd({ animated: true }), 60);
    return () => clearTimeout(t);
  }, [revealed, states, finished]);

  const setState = (index: number, patch: StepState) =>
    setStates((s) => ({ ...s, [index]: { ...s[index], ...patch } }));

  const next = () => {
    if (!currentDone) return;
    stopSpeaking();
    if (last) {
      setGain(completeLesson(areaId, lesson.chapter, total));
      setFinished(true);
      buzz('correct');
      play('done');
      return;
    }
    play('tick');
    setRevealed((r) => Math.min(total, r + 1));
  };
  useEffect(() => () => stopSpeaking(), []);

  const practice = chaptersInArea(areaId).find((c) => c.chapter.id === lesson.chapter);
  const firstPractice = practice?.questions.find((q) => pro || isFreeQuestion(q.id));

  const checkIndex = current.kind === 'check' && states[revealed - 1]?.pick === undefined ? revealed - 1 : null;
  const exampleIndex = current.kind === 'example' && !currentDone ? revealed - 1 : null;
  const pickKey = (i: number) =>
    checkIndex !== null && i < (current as CheckStep).options.length ? () => answerCheck(checkIndex, i) : undefined;
  const answerCheck = (index: number, pick: number) => {
    const step = lesson.steps[index] as CheckStep;
    const right = pick === step.answer;
    buzz(right ? 'correct' : 'wrong');
    play(right ? 'correct' : 'wrong');
    setState(index, { pick });
  };
  const advance = finished
    ? undefined
    : exampleIndex !== null
      ? () => setState(exampleIndex, { lines: (states[exampleIndex]?.lines ?? 0) + 1 })
      : currentDone
        ? next
        : undefined;
  useKeys({
    a: pickKey(0),
    b: pickKey(1),
    c: pickKey(2),
    d: pickKey(3),
    '1': pickKey(0),
    '2': pickKey(1),
    '3': pickKey(2),
    '4': pickKey(3),
    enter: advance,
    arrowright: advance,
    ' ': advance,
  });

  const title = `Chapter ${chapterNumber} · Lesson`;

  return (
    <>
      <Head>
        <title>{`Lesson: ${chapterTitle} · ${areaName} · FE Electrical Exam Prep`}</title>
      </Head>
      <Stack.Screen options={{ title }} />
      <View style={styles.flex}>
        <View style={[styles.progressWrap, { backgroundColor: palette.card, borderBottomColor: palette.border }]}>
          <View style={styles.progressInner}>
            <ProgressBar value={finished ? 1 : (revealed - 1) / total} style={styles.progressBar} />
            <Meta style={styles.progressText}>
              {finished ? 'Done' : `${revealed} of ${total}`}
            </Meta>
          </View>
        </View>
        <ScrollView ref={scroll} contentContainerStyle={styles.column} keyboardShouldPersistTaps="handled">
          <View style={styles.head}>
            <Meta>
              {areaName} · Chapter {chapterNumber}
            </Meta>
            <Text style={[styles.title, { color: palette.text }]}>{chapterTitle}</Text>
            <Meta>
              {lesson.goal} · about {lesson.minutes} min
            </Meta>
          </View>

          {lesson.steps.slice(0, revealed).map((step, index) => (
            <StepCard
              key={index}
              id={`${areaId}/${lesson.chapter}/${index}`}
              step={step}
              state={states[index]}
              onPick={(pick) => answerCheck(index, pick)}
              onMoreLines={() => setState(index, { lines: (states[index]?.lines ?? 0) + 1 })}
              onHint={() => setState(index, { hint: true })}
            />
          ))}

          {finished && (
            <Card style={{ borderColor: palette.accent }}>
              <Heading>Lesson done</Heading>
              {gain && (
                <XpToast gain={gain} correct robotName={progress.robotName} cosmetics={equippedCosmetics(progress)} />
              )}
              <Meta>
                Now put it to work: the practice questions of this chapter run from easy to hard, and the chapter quiz
                ticks the chapter off.
              </Meta>
              {firstPractice && practice && (
                <Button
                  title={`Practise chapter ${chapterNumber} (${practice.questions.length} questions)`}
                  onPress={() =>
                    router.replace({ pathname: '/question/[id]', params: { id: firstPractice.id, mode: 'chapter' } })
                  }
                />
              )}
              <Button
                title="Take the chapter quiz"
                kind="secondary"
                onPress={() => router.replace({ pathname: '/quiz/[area]/[chapter]', params: { area: areaId, chapter: lesson.chapter } })}
              />
              <TextLink label="Back to the course" onPress={() => router.dismissTo({ pathname: '/area/[id]', params: { id: areaId } })} />
            </Card>
          )}

          {!finished && (
            <View style={styles.footer}>
              <Button
                title={exampleIndex !== null ? 'Show the next line' : last ? 'Finish lesson' : 'Continue'}
                onPress={advance ?? (() => {})}
                disabled={!advance}
              />
              {Platform.OS === 'web' && (
                <Row style={styles.keys}>
                  <Meta>Keys:</Meta>
                  <Kbd>A</Kbd>
                  <Kbd>B</Kbd>
                  <Kbd>C</Kbd>
                  <Kbd>D</Kbd>
                  <Meta>answer ·</Meta>
                  <Kbd>Enter</Kbd>
                  <Meta>continue</Meta>
                </Row>
              )}
            </View>
          )}
        </ScrollView>
      </View>
    </>
  );
}

function StepCard({
  id,
  step,
  state,
  onPick,
  onMoreLines,
  onHint,
}: {
  id: string;
  step: LessonStep;
  state: StepState | undefined;
  onPick: (pick: number) => void;
  onMoreLines: () => void;
  onHint: () => void;
}) {
  switch (step.kind) {
    case 'idea':
      return <IdeaCard id={id} step={step} />;
    case 'story':
      return <StoryCard id={id} step={step} />;
    case 'sim':
      return <SimCard id={id} step={step} />;
    case 'example':
      return <ExampleCard step={step} shown={state?.lines ?? 0} onMore={onMoreLines} />;
    case 'check':
      return <CheckCard step={step} pick={state?.pick} hint={state?.hint ?? false} onPick={onPick} onHint={onHint} />;
    case 'recap':
      return <RecapCard step={step} />;
  }
}

function Label({ children }: { children: string }) {
  const palette = usePalette();
  return <Text style={[styles.label, { color: palette.accent }]}>{children.toUpperCase()}</Text>;
}

function IdeaCard({ id, step }: { id: string; step: IdeaStep }) {
  return (
    <VoltSays id={id} label={step.title} text={step.text}>
      {step.figure && <Figure figure={step.figure} />}
    </VoltSays>
  );
}

function StoryCard({ id, step }: { id: string; step: StoryStep }) {
  const palette = usePalette();
  return (
    <VoltSays id={id} mood="happy" label={step.when ? `${step.title} · ${step.when}` : step.title} text={step.text}>
      {step.figure && <Figure figure={step.figure} />}
      <Text style={[styles.storyFoot, { color: palette.muted }]}>Where it came from</Text>
    </VoltSays>
  );
}

function SimCard({ id, step }: { id: string; step: SimStep }) {
  const Sim = SIMS[step.sim];
  return (
    <VoltSays id={id} label={`Try it · ${step.title}`} text={step.text}>
      {Sim ? <Sim /> : null}
    </VoltSays>
  );
}

function ExampleCard({ step, shown, onMore }: { step: ExampleStep; shown: number; onMore: () => void }) {
  const palette = usePalette();
  const allLines = shown >= step.lines.length;
  const answerShown = shown > step.lines.length;
  return (
    <Card style={{ borderColor: palette.accent }}>
      <Label>{`Worked example · ${step.title}`}</Label>
      <RichText style={[styles.body, { color: palette.text }]}>{step.problem}</RichText>
      {step.figure && <Figure figure={step.figure} />}
      {step.lines.slice(0, shown).map((line, i) => (
        <Row key={i} style={styles.lineRow}>
          <View style={[styles.lineNumber, { backgroundColor: palette.accentSoft }]}>
            <Text style={[styles.lineNumberText, { color: palette.accent }]}>{i + 1}</Text>
          </View>
          <RichText style={[styles.body, styles.flex, { color: palette.text }]}>{line}</RichText>
        </Row>
      ))}
      {answerShown ? (
        <Text style={[styles.answer, { color: palette.correct }]}>{step.answer}</Text>
      ) : (
        <TextLink label={allLines ? 'Show the answer' : shown === 0 ? 'Show the first step' : 'Show the next step'} onPress={onMore} />
      )}
    </Card>
  );
}

function CheckCard({
  step,
  pick,
  hint,
  onPick,
  onHint,
}: {
  step: CheckStep;
  pick: number | undefined;
  hint: boolean;
  onPick: (pick: number) => void;
  onHint: () => void;
}) {
  const palette = usePalette();
  const answered = pick !== undefined;
  const correct = pick === step.answer;
  return (
    <Card>
      <Label>Quick check</Label>
      <RichText style={[styles.body, { color: palette.text }]}>{step.prompt}</RichText>
      {step.figure && <Figure figure={step.figure} />}
      <Options
        options={step.options}
        answer={step.answer}
        picked={answered ? pick : null}
        reveal={answered}
        onPick={(i) => onPick(i)}
        disabled={answered}
      />
      {!answered && step.hint && !hint && <TextLink label="Give me a hint" onPress={onHint} />}
      {!answered && hint && step.hint && <Meta>Hint: {step.hint}</Meta>}
      {answered && (
        <View style={styles.feedback}>
          <Text style={[styles.verdict, { color: correct ? palette.correct : palette.wrong }]}>
            {correct ? 'Right.' : `Not quite. The answer is ${LETTERS[step.answer]}.`}
          </Text>
          <RichText style={[styles.explanation, { color: palette.text }]}>{step.explanation}</RichText>
        </View>
      )}
    </Card>
  );
}

function RecapCard({ step }: { step: RecapStep }) {
  const palette = usePalette();
  return (
    <Card style={{ backgroundColor: palette.accentSoft, borderColor: palette.accentSoft }}>
      <Label>{step.title ?? 'Recap'}</Label>
      {step.items.map((item, i) => (
        <Row key={i} style={styles.lineRow}>
          <Text style={[styles.bullet, { color: palette.accent }]}>•</Text>
          <RichText style={[styles.body, styles.flex, { color: palette.text }]}>{item}</RichText>
        </Row>
      ))}
    </Card>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  center: { flex: 1, alignItems: 'center', justifyContent: 'center', padding: spacing.m },
  column: {
    width: '100%',
    maxWidth: MAX_CONTENT_WIDTH,
    alignSelf: 'center',
    padding: spacing.m,
    paddingBottom: spacing.xl,
    gap: spacing.m,
  },
  progressWrap: { borderBottomWidth: StyleSheet.hairlineWidth },
  progressInner: {
    width: '100%',
    maxWidth: MAX_CONTENT_WIDTH,
    alignSelf: 'center',
    paddingHorizontal: spacing.m,
    paddingVertical: spacing.s,
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.m,
  },
  progressBar: { flex: 1, height: 6 },
  progressText: { minWidth: 56, textAlign: 'right' },
  head: { gap: spacing.xs },
  title: { ...display('700'), fontSize: 24, lineHeight: 30, letterSpacing: -0.3 },
  label: { fontSize: 11, fontWeight: '700', letterSpacing: 1 },
  body: { fontSize: 17, lineHeight: 26 },
  lineRow: { alignItems: 'flex-start', gap: spacing.s },
  lineNumber: { width: 24, height: 24, borderRadius: 12, alignItems: 'center', justifyContent: 'center', marginTop: 1 },
  lineNumberText: { fontSize: 12, fontWeight: '700' },
  answer: { ...display('700'), fontSize: 17, lineHeight: 24 },
  bullet: { fontSize: 17, lineHeight: 26, width: 14 },
  feedback: { gap: spacing.xs },
  verdict: { ...display('700'), fontSize: 16 },
  explanation: { fontSize: 15, lineHeight: 22 },
  footer: { gap: spacing.s },
  storyFoot: { fontSize: 11, fontWeight: '700', letterSpacing: 1, textTransform: 'uppercase' },
  keys: { justifyContent: 'center', flexWrap: 'wrap' },
});
