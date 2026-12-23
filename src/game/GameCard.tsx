import { router } from 'expo-router';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { spacing, usePalette } from '@/theme';
import { Meta, ProgressBar } from '@/ui';
import { Robot } from './Robot';
import { levelProgress, nextStage, recentDays, stageForLevel } from './rules';
import { equippedCosmetics, gameStats, type Progress } from '@/store/progress';

/** The robot, level, XP and streak at the top of the home screen. Tap for the robot screen. */
export function GameCard({ progress }: { progress: Progress }) {
  const palette = usePalette();
  const stats = gameStats(progress);
  const lp = levelProgress(progress.xp);
  const stage = stageForLevel(lp.level);
  const next = nextStage(lp.level);
  const days = recentDays(progress.days, 14);
  const streak = stats.streak;

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={`${progress.robotName}, level ${lp.level}. Open the robot screen.`}
      onPress={() => router.push('/robot')}
      style={({ pressed }) => [
        styles.card,
        { backgroundColor: palette.card, borderColor: palette.border, opacity: pressed ? 0.85 : 1 },
      ]}
    >
      <View style={styles.top}>
        <Robot stage={stage} cosmetics={equippedCosmetics(progress, stats)} size={88} />
        <View style={styles.text}>
          <View style={styles.nameRow}>
            <Text style={[styles.name, { color: palette.text }]}>{progress.robotName}</Text>
            <Text style={[styles.level, { color: palette.accent }]}>Level {lp.level}</Text>
          </View>
          <ProgressBar value={lp.fraction} />
          <Meta>
            {lp.into} / {lp.span} XP to level {lp.level + 1}
            {next ? ` · ${next.name.toLowerCase()} at level ${next.level}` : ' · fully built'}
          </Meta>
          <View style={styles.streakRow}>
            <Text style={[styles.streak, { color: streak.current > 0 ? palette.warn : palette.muted }]}>
              {streak.current > 0 ? `🔥 ${streak.current}-day streak` : 'No streak yet'}
            </Text>
            <Meta>{streak.todayDone ? 'Today is done' : `${streak.todayCount}/5 today`}</Meta>
          </View>
        </View>
      </View>
      <View style={styles.days} accessibilityLabel="The last 14 days">
        {days.map((d) => (
          <View
            key={d.key}
            style={[
              styles.day,
              {
                backgroundColor: d.done ? palette.warn : d.count > 0 ? palette.accentSoft : palette.cardAlt,
                borderColor: d.key === days[days.length - 1].key ? palette.accent : 'transparent',
              },
            ]}
          />
        ))}
      </View>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: { padding: spacing.m, borderRadius: 16, borderWidth: StyleSheet.hairlineWidth, gap: spacing.s },
  top: { flexDirection: 'row', alignItems: 'center', gap: spacing.m },
  text: { flex: 1, gap: 6 },
  nameRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline' },
  name: { fontSize: 18, fontWeight: '700' },
  level: { fontSize: 14, fontWeight: '700' },
  streakRow: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  streak: { fontSize: 14, fontWeight: '600' },
  days: { flexDirection: 'row', gap: 4 },
  day: { flex: 1, height: 8, borderRadius: 3, borderWidth: 1.5 },
});
