import { router } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Alert, Platform, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { AREA_BY_ID } from '@/data/areas';
import { questionById } from '@/data/bank';
import { finishExam, goTo, pick, secondsLeft, toggleFlag, useExamSession, type ExamSession } from '@/exam/session';
import { MAX_CONTENT_WIDTH, display, monospace, spacing, tint, usePalette } from '@/theme';
import { Button, Kbd, Meta } from '@/ui';
import { Figure } from '@/ui/Figure';
import { Options } from '@/ui/Options';
import { RichText } from '@/ui/RichText';
import { useKeys } from '@/ui/useKeys';

export default function ExamRunScreen() {
  const palette = usePalette();
  const insets = useSafeAreaInsets();
  const { session, loaded } = useExamSession();
  const [now, setNow] = useState(() => Date.now());
  const [showGrid, setShowGrid] = useState(false);
  /** Set once the exam is being submitted, so the "no session" redirect below stays out of the way. */
  const leaving = useRef(false);

  const submit = (s: ExamSession, timedOut: boolean) => {
    if (leaving.current) return;
    leaving.current = true;
    const result = finishExam(s);
    router.replace({ pathname: '/exam/result/[id]', params: { id: result.id, timedOut: timedOut ? '1' : '0' } });
  };

  useEffect(() => {
    const t = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(t);
  }, []);

  useEffect(() => {
    if (loaded && !session && !leaving.current) router.replace('/exam');
  }, [loaded, session]);

  const left = session ? secondsLeft(session, now) : 0;

  useEffect(() => {
    if (session && left === 0) submit(session, true);
  }, [session, left]);

  // Web keyboard shortcuts: A to D pick (again to clear), arrows move, F flags.
  const current = session?.current ?? 0;
  const count = session?.questionIds.length ?? 0;
  const pickKey = (i: 0 | 1 | 2 | 3) =>
    session && !showGrid ? () => pick(current, session.picks[current] === i ? null : i) : undefined;
  useKeys({
    a: pickKey(0),
    b: pickKey(1),
    c: pickKey(2),
    d: pickKey(3),
    '1': pickKey(0),
    '2': pickKey(1),
    '3': pickKey(2),
    '4': pickKey(3),
    arrowright: session && current < count - 1 ? () => goTo(current + 1) : undefined,
    arrowleft: session && current > 0 ? () => goTo(current - 1) : undefined,
    f: session && !showGrid ? () => toggleFlag(current) : undefined,
    escape: showGrid ? () => setShowGrid(false) : undefined,
  });

  if (!session) return null;

  const index = session.current;
  const question = questionById(session.questionIds[index]);
  if (!question) return null;
  const total = session.questionIds.length;
  const answeredCount = session.picks.filter((p) => p !== null).length;
  const urgent = left < 300;

  const confirmSubmit = () => {
    const blank = total - answeredCount;
    const message = blank
      ? `${blank} question${blank === 1 ? ' is' : 's are'} still blank. Submit anyway?`
      : 'Submit the exam and see your score?';
    if (Platform.OS === 'web') {
      if (window.confirm(message)) submit(session, false);
      return;
    }
    Alert.alert('Submit exam', message, [
      { text: 'Keep going', style: 'cancel' },
      { text: 'Submit', style: 'destructive', onPress: () => submit(session, false) },
    ]);
  };

  return (
    <View style={[styles.screen, { backgroundColor: palette.background, paddingTop: insets.top }]}>
      <View style={[styles.bar, { backgroundColor: palette.card, borderColor: palette.border }]}>
        <View style={styles.barInner}>
          <Pressable accessibilityRole="button" onPress={() => setShowGrid((v) => !v)} hitSlop={8}>
            <Text style={[styles.counter, { color: palette.text }]}>
              {index + 1} / {total}
            </Text>
            <Meta>{answeredCount} answered · tap to jump</Meta>
          </Pressable>
          <Text style={[styles.clock, { color: urgent ? palette.wrong : palette.text, fontFamily: monospace }]}>
            {formatClock(left)}
          </Text>
          <Pressable
            accessibilityRole="button"
            onPress={confirmSubmit}
            hitSlop={8}
            style={({ pressed }) => [styles.submit, { backgroundColor: palette.accent, opacity: pressed ? 0.8 : 1 }]}
          >
            <Text style={[styles.submitText, { color: palette.onAccent }]}>Submit</Text>
          </Pressable>
        </View>
      </View>

      {showGrid ? (
        <ScrollView contentContainerStyle={styles.column}>
          <Meta>Tap a number to jump to it. Flagged questions have a ring.</Meta>
          <View style={styles.grid}>
            {session.questionIds.map((_, i) => {
              const done = session.picks[i] !== null;
              const flagged = session.flagged[i];
              return (
                <Pressable
                  key={i}
                  accessibilityRole="button"
                  onPress={() => {
                    goTo(i);
                    setShowGrid(false);
                  }}
                  style={[
                    styles.cell,
                    {
                      backgroundColor: done ? palette.accentSoft : palette.card,
                      borderColor: flagged ? palette.warn : i === index ? palette.accent : palette.border,
                      borderWidth: flagged || i === index ? 2 : StyleSheet.hairlineWidth,
                    },
                  ]}
                >
                  <Text style={[styles.cellText, { color: done ? palette.accent : palette.muted }]}>{i + 1}</Text>
                </Pressable>
              );
            })}
          </View>
        </ScrollView>
      ) : (
        <ScrollView contentContainerStyle={styles.column} keyboardShouldPersistTaps="handled">
          <View style={styles.topRow}>
            <Meta style={styles.topic}>
              {AREA_BY_ID[question.area].name} · {question.topic}
            </Meta>
            <Pressable accessibilityRole="button" onPress={() => toggleFlag(index)} hitSlop={8}>
              <Text
                style={[
                  styles.flag,
                  {
                    color: session.flagged[index] ? palette.warn : palette.muted,
                    backgroundColor: session.flagged[index] ? tint(palette.warn) : 'transparent',
                  },
                ]}
              >
                {session.flagged[index] ? '⚑ Flagged' : '⚐ Flag'}
              </Text>
            </Pressable>
          </View>
          <RichText style={[styles.stem, { color: palette.text }]}>{question.stem}</RichText>
          {question.figure && <Figure figure={question.figure} />}
          <Options
            options={question.options}
            answer={question.answer}
            picked={session.picks[index]}
            reveal={false}
            onPick={(i) => pick(index, session.picks[index] === i ? null : i)}
          />
          <Meta>Tap your choice again to clear it.</Meta>
          {Platform.OS === 'web' && (
            <View style={styles.keys}>
              <Meta>Keys:</Meta>
              <Kbd>A</Kbd>
              <Meta>to</Meta>
              <Kbd>D</Kbd>
              <Meta>answer ·</Meta>
              <Kbd>←</Kbd>
              <Kbd>→</Kbd>
              <Meta>move ·</Meta>
              <Kbd>F</Kbd>
              <Meta>flag</Meta>
            </View>
          )}
        </ScrollView>
      )}

      <View
        style={[
          styles.footer,
          { backgroundColor: palette.card, borderColor: palette.border, paddingBottom: insets.bottom + spacing.s },
        ]}
      >
        <View style={styles.footerInner}>
          <Button
            title="Previous"
            kind="secondary"
            disabled={index === 0}
            onPress={() => goTo(index - 1)}
            style={styles.flex}
          />
          {index < total - 1 ? (
            <Button title="Next" onPress={() => goTo(index + 1)} style={styles.flex} />
          ) : (
            <Button title="Submit" onPress={confirmSubmit} style={styles.flex} />
          )}
        </View>
      </View>
    </View>
  );
}

function formatClock(seconds: number): string {
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  const mm = String(m).padStart(2, '0');
  const ss = String(s).padStart(2, '0');
  return h > 0 ? `${h}:${mm}:${ss}` : `${mm}:${ss}`;
}

const styles = StyleSheet.create({
  screen: { flex: 1 },
  flex: { flex: 1 },
  bar: { borderBottomWidth: StyleSheet.hairlineWidth },
  barInner: {
    width: '100%',
    maxWidth: MAX_CONTENT_WIDTH,
    alignSelf: 'center',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: spacing.m,
    paddingHorizontal: spacing.m,
    paddingVertical: spacing.s,
  },
  counter: { fontSize: 17, ...display('700') },
  clock: { fontSize: 20, fontWeight: '700', letterSpacing: 1 },
  submit: { paddingVertical: 8, paddingHorizontal: 14, borderRadius: 10 },
  submitText: { fontWeight: '700' },
  column: {
    width: '100%',
    maxWidth: MAX_CONTENT_WIDTH,
    alignSelf: 'center',
    padding: spacing.m,
    gap: spacing.m,
  },
  topRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: spacing.s },
  topic: { flex: 1, textTransform: 'capitalize' },
  flag: {
    fontSize: 14,
    fontWeight: '600',
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 999,
    overflow: 'hidden',
  },
  stem: { fontSize: 18, lineHeight: 27 },
  keys: { flexDirection: 'row', alignItems: 'center', flexWrap: 'wrap', gap: 6 },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: spacing.s },
  cell: { width: 48, height: 44, borderRadius: 10, alignItems: 'center', justifyContent: 'center' },
  cellText: { fontSize: 15, fontWeight: '700' },
  footer: { borderTopWidth: StyleSheet.hairlineWidth, paddingTop: spacing.s },
  footerInner: {
    width: '100%',
    maxWidth: MAX_CONTENT_WIDTH,
    alignSelf: 'center',
    flexDirection: 'row',
    gap: spacing.s,
    paddingHorizontal: spacing.m,
  },
});
