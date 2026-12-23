import { Stack, router, useLocalSearchParams } from 'expo-router';
import { useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';

import { AREA_BY_ID } from '@/data/areas';
import { questionById, questionsInArea } from '@/data/bank';
import { spacing, usePalette } from '@/theme';

const LETTERS = ['A', 'B', 'C', 'D'] as const;

export default function QuestionScreen() {
  const palette = usePalette();
  const { id } = useLocalSearchParams<{ id: string }>();
  const question = questionById(id);
  const [picked, setPicked] = useState<number | null>(null);

  if (!question) {
    return (
      <View style={styles.center}>
        <Text style={{ color: palette.muted }}>Unknown question.</Text>
      </View>
    );
  }

  const area = AREA_BY_ID[question.area];
  const siblings = questionsInArea(question.area);
  const position = siblings.findIndex((q) => q.id === question.id);
  const next = siblings[position + 1];
  const answered = picked !== null;

  const goNext = () => {
    if (!next) return;
    setPicked(null);
    router.replace({ pathname: '/question/[id]', params: { id: next.id } });
  };

  return (
    <>
      <Stack.Screen options={{ title: `${area.name} · ${position + 1} of ${siblings.length}` }} />
      <ScrollView contentContainerStyle={styles.content}>
        <Text style={[styles.topic, { color: palette.muted }]}>{question.topic}</Text>
        <Text style={[styles.stem, { color: palette.text }]}>{question.stem}</Text>

        <View style={styles.options}>
          {question.options.map((option, index) => {
            const isAnswer = index === question.answer;
            const isPicked = index === picked;
            let border = palette.border;
            let background = palette.card;
            if (answered && isAnswer) {
              border = palette.correct;
              background = tint(palette.correct);
            } else if (answered && isPicked) {
              border = palette.wrong;
              background = tint(palette.wrong);
            }
            return (
              <Pressable
                key={LETTERS[index]}
                disabled={answered}
                onPress={() => setPicked(index)}
                style={({ pressed }) => [
                  styles.option,
                  { borderColor: border, backgroundColor: background, opacity: pressed ? 0.7 : 1 },
                ]}
              >
                <Text style={[styles.letter, { color: palette.muted }]}>{LETTERS[index]}</Text>
                <Text style={[styles.optionText, { color: palette.text }]}>{option}</Text>
              </Pressable>
            );
          })}
        </View>

        {answered && (
          <View style={[styles.explanation, { backgroundColor: palette.card, borderColor: palette.border }]}>
            <Text
              style={[styles.verdict, { color: picked === question.answer ? palette.correct : palette.wrong }]}
            >
              {picked === question.answer ? 'Correct.' : `Not quite. The answer is ${LETTERS[question.answer]}.`}
            </Text>
            <Text style={[styles.body, { color: palette.text }]}>{question.explanation}</Text>
            <Text style={[styles.handbook, { color: palette.muted }]}>Reference Handbook: {question.handbook}</Text>
          </View>
        )}

        {answered && next && (
          <Pressable
            onPress={goNext}
            style={({ pressed }) => [styles.next, { backgroundColor: palette.accent, opacity: pressed ? 0.8 : 1 }]}
          >
            <Text style={[styles.nextText, { color: palette.onAccent }]}>Next question</Text>
          </Pressable>
        )}
        {answered && !next && (
          <Text style={[styles.done, { color: palette.muted }]}>Last question in this area.</Text>
        )}
      </ScrollView>
    </>
  );
}

/** A light wash of a colour for an option background, 20% opacity. */
function tint(hex: string): string {
  return `${hex}33`;
}

const styles = StyleSheet.create({
  center: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  content: { padding: spacing.m, gap: spacing.m },
  topic: { fontSize: 13, textTransform: 'capitalize' },
  stem: { fontSize: 18, lineHeight: 26 },
  options: { gap: spacing.s },
  option: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: spacing.m,
    padding: spacing.m,
    borderRadius: 12,
    borderWidth: 1,
  },
  letter: { fontSize: 16, fontWeight: '700', width: 18 },
  optionText: { flex: 1, fontSize: 16, lineHeight: 22 },
  explanation: {
    padding: spacing.m,
    borderRadius: 12,
    borderWidth: StyleSheet.hairlineWidth,
    gap: spacing.s,
  },
  verdict: { fontSize: 16, fontWeight: '700' },
  body: { fontSize: 15, lineHeight: 22 },
  handbook: { fontSize: 13, marginTop: spacing.xs },
  next: { padding: spacing.m, borderRadius: 12, alignItems: 'center' },
  nextText: { fontSize: 16, fontWeight: '600' },
  done: { textAlign: 'center', fontSize: 14 },
});
