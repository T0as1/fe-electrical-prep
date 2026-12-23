import { useState } from 'react';
import { Animated, Pressable, StyleSheet, Text, View } from 'react-native';

import { display, spacing, tint, usePalette } from '@/theme';
import { RichText } from './RichText';

export const LETTERS = ['A', 'B', 'C', 'D'] as const;

/**
 * The four options of a question.
 *
 * In practice (`reveal` true) the right answer turns green and a wrong pick
 * turns red as soon as one is chosen. In an exam (`reveal` false) the pick is
 * only highlighted, and can be changed until the exam is submitted. The
 * picked option pops a little, so a tap feels like it landed.
 */
export function Options({
  options,
  answer,
  picked,
  reveal,
  onPick,
  disabled,
}: {
  options: readonly string[];
  answer: number;
  picked: number | null;
  reveal: boolean;
  onPick: (index: 0 | 1 | 2 | 3) => void;
  disabled?: boolean;
}) {
  const palette = usePalette();
  const scales = useState(() => [0, 1, 2, 3].map(() => new Animated.Value(1)))[0];

  const press = (index: 0 | 1 | 2 | 3) => {
    const scale = scales[index];
    scale.setValue(1);
    Animated.sequence([
      Animated.timing(scale, { toValue: 0.97, duration: 70, useNativeDriver: true }),
      Animated.spring(scale, { toValue: 1, friction: 4, tension: 120, useNativeDriver: true }),
    ]).start();
    onPick(index);
  };

  return (
    <View style={styles.options}>
      {options.map((option, index) => {
        const isAnswer = index === answer;
        const isPicked = index === picked;
        let border = palette.border;
        let background = palette.card;
        let letterColor = palette.muted;
        if (reveal && picked !== null && isAnswer) {
          border = palette.correct;
          background = tint(palette.correct);
          letterColor = palette.correct;
        } else if (reveal && isPicked) {
          border = palette.wrong;
          background = tint(palette.wrong);
          letterColor = palette.wrong;
        } else if (!reveal && isPicked) {
          border = palette.accent;
          background = palette.accentSoft;
          letterColor = palette.accent;
        }
        return (
          <Animated.View key={LETTERS[index]} style={{ transform: [{ scale: scales[index] }] }}>
            <Pressable
              accessibilityRole="radio"
              accessibilityState={{ selected: isPicked, disabled }}
              disabled={disabled}
              onPress={() => press(index as 0 | 1 | 2 | 3)}
              style={({ pressed }) => [
                styles.option,
                { borderColor: border, backgroundColor: background, opacity: pressed && !disabled ? 0.7 : 1 },
              ]}
            >
              <Text style={[styles.letter, display('700'), { color: letterColor }]}>{LETTERS[index]}</Text>
              <RichText style={[styles.optionText, { color: palette.text }]}>{option}</RichText>
            </Pressable>
          </Animated.View>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  options: { gap: spacing.s },
  option: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: spacing.m,
    padding: spacing.m,
    borderRadius: 12,
    borderWidth: 1.5,
  },
  letter: { fontSize: 17, width: 20, lineHeight: 22 },
  optionText: { flex: 1, fontSize: 16, lineHeight: 22 },
});
