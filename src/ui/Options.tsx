import { Pressable, StyleSheet, Text, View } from 'react-native';

import { spacing, tint, usePalette } from '@/theme';

export const LETTERS = ['A', 'B', 'C', 'D'] as const;

/**
 * The four options of a question.
 *
 * In practice (`reveal` true) the right answer turns green and a wrong pick
 * turns red as soon as one is chosen. In an exam (`reveal` false) the pick is
 * only highlighted, and can be changed until the exam is submitted.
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
          <Pressable
            key={LETTERS[index]}
            accessibilityRole="radio"
            accessibilityState={{ selected: isPicked, disabled }}
            disabled={disabled}
            onPress={() => onPick(index as 0 | 1 | 2 | 3)}
            style={({ pressed }) => [
              styles.option,
              { borderColor: border, backgroundColor: background, opacity: pressed && !disabled ? 0.7 : 1 },
            ]}
          >
            <Text style={[styles.letter, { color: letterColor }]}>{LETTERS[index]}</Text>
            <Text style={[styles.optionText, { color: palette.text }]}>{option}</Text>
          </Pressable>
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
  letter: { fontSize: 16, fontWeight: '800', width: 18, lineHeight: 22 },
  optionText: { flex: 1, fontSize: 16, lineHeight: 22 },
});
