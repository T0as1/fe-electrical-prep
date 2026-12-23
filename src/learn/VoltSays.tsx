import type { ReactNode } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { Robot, type Mood } from '@/game/Robot';
import { levelForXp, stageForLevel } from '@/game/rules';
import { equippedCosmetics, useProgress } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { RichText } from '@/ui/RichText';
import { speak, useSpeaking } from './speech';

/**
 * The robot teaching: the student's own Volt (same stage, same cosmetics)
 * beside a speech bubble. A small Listen control reads the words aloud.
 */
export function VoltSays({
  id,
  mood = 'idle',
  label,
  text,
  children,
}: {
  /** Unique per step, for the read-aloud state. */
  id: string;
  mood?: Mood;
  /** Small caption above the bubble, such as "Where it came from". */
  label?: string;
  text: string;
  /** Anything that belongs inside the bubble under the text: a figure, a playground. */
  children?: ReactNode;
}) {
  const palette = usePalette();
  const progress = useProgress();
  const speaking = useSpeaking(id);
  const stage = stageForLevel(levelForXp(progress.xp));
  const cosmetics = equippedCosmetics(progress);

  return (
    <View style={styles.row}>
      <View style={styles.robot}>
        <Robot stage={stage} cosmetics={cosmetics} size={60} mood={speaking ? 'happy' : mood} animate={false} />
        <Text style={[styles.name, { color: palette.muted }]} numberOfLines={1}>
          {progress.robotName}
        </Text>
      </View>
      <View style={[styles.bubble, { backgroundColor: palette.card, borderColor: palette.border }]}>
        <View style={[styles.tail, { backgroundColor: palette.card, borderColor: palette.border }]} />
        <View style={styles.bubbleHead}>
          {label ? <Text style={[styles.label, { color: palette.accent }]}>{label.toUpperCase()}</Text> : <View />}
          <Pressable
            accessibilityRole="button"
            accessibilityLabel={speaking ? 'Stop reading aloud' : 'Read this aloud'}
            onPress={() => speak(id, text)}
            hitSlop={8}
            style={({ pressed }) => [styles.listen, { opacity: pressed ? 0.6 : 1 }]}
          >
            <Text style={[styles.listenText, { color: speaking ? palette.accent : palette.muted }]}>
              {speaking ? '■ Stop' : '▶ Listen'}
            </Text>
          </Pressable>
        </View>
        <RichText style={[styles.text, { color: palette.text }]}>{text}</RichText>
        {children}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', alignItems: 'flex-start', gap: spacing.s },
  robot: { alignItems: 'center', width: 64, paddingTop: spacing.xs },
  name: { fontSize: 11, fontWeight: '600', marginTop: 2 },
  bubble: {
    flex: 1,
    padding: spacing.m,
    borderRadius: 16,
    borderTopLeftRadius: 4,
    borderWidth: StyleSheet.hairlineWidth,
    gap: spacing.s,
  },
  tail: {
    position: 'absolute',
    left: -6,
    top: 14,
    width: 12,
    height: 12,
    transform: [{ rotate: '45deg' }],
    borderLeftWidth: StyleSheet.hairlineWidth,
    borderBottomWidth: StyleSheet.hairlineWidth,
  },
  bubbleHead: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  label: { fontSize: 11, fontWeight: '700', letterSpacing: 1 },
  listen: { paddingHorizontal: 4 },
  listenText: { fontSize: 12, fontWeight: '700' },
  text: { fontSize: 17, lineHeight: 26 },
});
