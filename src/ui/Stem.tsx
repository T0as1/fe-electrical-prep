import { StyleSheet, Text, View, type StyleProp, type TextStyle } from 'react-native';

import { monospace, spacing, usePalette } from '@/theme';
import { RichText } from './RichText';

/**
 * A question's stem. Paragraphs are separated by blank lines; a paragraph
 * that is code (pseudocode, several lines) is set in a monospace box so
 * indentation survives. Everything else is rich text.
 */
export function Stem({ text, style }: { text: string; style?: StyleProp<TextStyle> }) {
  const palette = usePalette();
  const parts = text.split(/\n\n+/);
  if (parts.length === 1) return <RichText style={style}>{text}</RichText>;
  return (
    <View style={styles.stack}>
      {parts.map((part, index) =>
        looksLikeCode(part) ? (
          <View key={index} style={[styles.code, { backgroundColor: palette.cardAlt, borderColor: palette.border }]}>
            <Text style={[styles.codeText, { color: palette.text, fontFamily: monospace }]}>{part}</Text>
          </View>
        ) : (
          <RichText key={index} style={style}>
            {part}
          </RichText>
        ),
      )}
    </View>
  );
}

function looksLikeCode(part: string): boolean {
  return part.includes('\n') || /^(for|while|if|int|void|def|function|return)\b/.test(part);
}

const styles = StyleSheet.create({
  stack: { gap: spacing.s },
  code: {
    paddingVertical: spacing.s,
    paddingHorizontal: spacing.m,
    borderRadius: 10,
    borderWidth: StyleSheet.hairlineWidth,
  },
  codeText: { fontSize: 14, lineHeight: 21 },
});
