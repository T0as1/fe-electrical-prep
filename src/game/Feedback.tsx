import * as Haptics from 'expo-haptics';
import { useEffect, useState } from 'react';
import { Animated, Platform, StyleSheet, Text, View, type StyleProp, type TextStyle } from 'react-native';

import type { Gain } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { Meta } from '@/ui';
import { Robot } from './Robot';
import { STAGES, type Slot } from './rules';

/** A buzz on the phone; nothing on the web. Never throws. */
export function buzz(kind: 'correct' | 'wrong' | 'tap'): void {
  if (Platform.OS === 'web') return;
  const run =
    kind === 'tap'
      ? Haptics.selectionAsync()
      : Haptics.notificationAsync(
          kind === 'correct' ? Haptics.NotificationFeedbackType.Success : Haptics.NotificationFeedbackType.Error,
        );
  run.catch(() => {});
}

/** "+25 XP · first try" sliding in after an answer, with a level-up or upgrade banner when one happened. */
export function XpToast({
  gain,
  correct,
  robotName,
  cosmetics,
}: {
  gain: Gain;
  correct: boolean;
  robotName: string;
  cosmetics: Record<Slot, string>;
}) {
  const palette = usePalette();
  const anim = useState(() => new Animated.Value(0))[0];

  useEffect(() => {
    anim.setValue(0);
    Animated.spring(anim, { toValue: 1, friction: 6, tension: 80, useNativeDriver: true }).start();
  }, [anim, gain]);

  const translateY = anim.interpolate({ inputRange: [0, 1], outputRange: [10, 0] });
  const levelUp = gain.levelAfter > gain.levelBefore;
  const upgraded = gain.stageAfter > gain.stageBefore;
  const stage = STAGES[gain.stageAfter - 1];

  return (
    <Animated.View style={[styles.wrap, { opacity: anim, transform: [{ translateY }] }]}>
      <View style={[styles.pill, { backgroundColor: correct ? palette.correct : palette.cardAlt }]}>
        <Text style={[styles.pillText, { color: correct ? '#FFFFFF' : palette.text }]}>
          +{gain.xp} XP{gain.firstTry && correct ? ' · first try' : ''}
        </Text>
      </View>
      {levelUp && (
        <View style={[styles.banner, { backgroundColor: palette.accentSoft, borderColor: palette.accent }]}>
          {upgraded && <Robot stage={gain.stageAfter} cosmetics={cosmetics} size={64} mood="happy" />}
          <View style={styles.bannerText}>
            <Text style={[styles.bannerTitle, { color: palette.text }]}>
              Level {gain.levelAfter}!{upgraded ? ` ${robotName} got ${stage.name.toLowerCase()}.` : ''}
            </Text>
            <Meta>{upgraded ? stage.gained : 'Keep going: the next upgrade is on the robot screen.'}</Meta>
          </View>
        </View>
      )}
    </Animated.View>
  );
}

/** The percent counting up from 0 on the results screen. */
export function CountUp({ to, style }: { to: number; style?: StyleProp<TextStyle> }) {
  const [shown, setShown] = useState(0);

  useEffect(() => {
    const started = Date.now();
    const duration = 900;
    let frame = 0;
    const tick = () => {
      const t = Math.min(1, (Date.now() - started) / duration);
      const eased = 1 - (1 - t) * (1 - t);
      setShown(Math.round(to * eased));
      if (t < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [to]);

  return <Text style={style}>{shown}%</Text>;
}

const styles = StyleSheet.create({
  wrap: { gap: spacing.s },
  pill: { alignSelf: 'flex-start', paddingHorizontal: 12, paddingVertical: 6, borderRadius: 999 },
  pillText: { fontSize: 14, fontWeight: '700' },
  banner: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.m,
    padding: spacing.m,
    borderRadius: 14,
    borderWidth: 1.5,
  },
  bannerText: { flex: 1, gap: 2 },
  bannerTitle: { fontSize: 16, fontWeight: '700' },
});
