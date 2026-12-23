import Head from 'expo-router/head';
import type { Metadata } from 'expo-router/server';
import { useState } from 'react';
import { Pressable, StyleSheet, Text, TextInput, View } from 'react-native';

import { Robot } from '@/game/Robot';
import {
  ACHIEVEMENTS,
  COSMETICS,
  STAGES,
  levelProgress,
  stageForLevel,
  unlockedCosmetics,
  xpForLevel,
  type Slot,
} from '@/game/rules';
import { equip, equippedCosmetics, gameStats, renameRobot, useProgress } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { Badge, Card, Heading, Meta, ProgressBar, Row, Screen } from '@/ui';

export function generateMetadata(): Metadata {
  return { title: 'Your robot · FE Electrical Exam Prep' };
}

const SLOTS: { slot: Slot; title: string }[] = [
  { slot: 'color', title: 'Paint' },
  { slot: 'hat', title: 'Hats' },
  { slot: 'face', title: 'Faces' },
  { slot: 'accessory', title: 'Extras' },
];

export default function RobotScreen() {
  const palette = usePalette();
  const progress = useProgress();
  const stats = gameStats(progress);
  const lp = levelProgress(progress.xp);
  const stage = stageForLevel(lp.level);
  const unlocked = unlockedCosmetics(stats);
  const equipped = equippedCosmetics(progress, stats);
  const [editingName, setEditingName] = useState(false);
  const [name, setName] = useState(progress.robotName);
  const achievementById = new Map(ACHIEVEMENTS.map((a) => [a.id, a]));

  const commitName = () => {
    renameRobot(name);
    setEditingName(false);
  };

  return (
    <Screen>
      <Head>
        <title>{'Your robot · FE Electrical Exam Prep'}</title>
      </Head>
      <Card style={styles.hero}>
        <Robot stage={stage} cosmetics={equipped} size={150} />
        {editingName ? (
          <TextInput
            value={name}
            onChangeText={setName}
            onBlur={commitName}
            onSubmitEditing={commitName}
            autoFocus
            maxLength={16}
            style={[styles.nameInput, { color: palette.text, borderColor: palette.accent }]}
          />
        ) : (
          <Pressable accessibilityRole="button" onPress={() => setEditingName(true)} hitSlop={8}>
            <Text style={[styles.name, { color: palette.text }]}>
              {progress.robotName} <Text style={{ color: palette.muted, fontSize: 14 }}>✎</Text>
            </Text>
          </Pressable>
        )}
        <Text style={[styles.level, { color: palette.accent }]}>Level {lp.level}</Text>
        <ProgressBar value={lp.fraction} style={styles.bar} />
        <Meta>
          {lp.into} / {lp.span} XP to level {lp.level + 1} · {progress.xp.toLocaleString()} XP in all
        </Meta>
        <Meta>
          Every answer is worth 10 XP, 15 when it is right, 25 the first time you get a question right. Mock exams pay 2
          XP a question, plus 50 for a passing score.
        </Meta>
      </Card>

      <Heading>Upgrades</Heading>
      <Card>
        {STAGES.map((s) => {
          const reached = lp.level >= s.level;
          return (
            <Row key={s.stage} style={styles.stageRow}>
              <View style={[styles.stageDot, { backgroundColor: reached ? palette.accent : palette.cardAlt }]} />
              <View style={styles.flex}>
                <Text style={[styles.stageName, { color: reached ? palette.text : palette.muted }]}>
                  {s.stage}. {s.name}
                  {reached ? '' : ` · level ${s.level} (${xpForLevel(s.level).toLocaleString()} XP)`}
                </Text>
                <Meta>{s.gained}</Meta>
              </View>
            </Row>
          );
        })}
      </Card>

      {SLOTS.map(({ slot, title }) => (
        <View key={slot} style={styles.section}>
          <Heading>{title}</Heading>
          <View style={styles.grid}>
            {COSMETICS.filter((c) => c.slot === slot).map((c) => {
              const own = unlocked.has(c.id);
              const on = equipped[slot] === c.id;
              const need = c.unlockedBy ? achievementById.get(c.unlockedBy) : undefined;
              return (
                <Pressable
                  key={c.id}
                  accessibilityRole="button"
                  accessibilityState={{ selected: on, disabled: !own }}
                  disabled={!own}
                  onPress={() => equip(slot, c.id)}
                  style={[
                    styles.item,
                    {
                      backgroundColor: palette.card,
                      borderColor: on ? palette.accent : palette.border,
                      borderWidth: on ? 2 : StyleSheet.hairlineWidth,
                      opacity: own ? 1 : 0.55,
                    },
                  ]}
                >
                  <Robot stage={stage} cosmetics={{ ...equipped, [slot]: c.id }} size={56} animate={false} />
                  <Text style={[styles.itemName, { color: palette.text }]}>{c.name}</Text>
                  <Meta style={styles.itemMeta}>
                    {own ? (on ? 'Equipped' : 'Tap to wear') : `🔒 ${need?.title ?? ''}`}
                  </Meta>
                </Pressable>
              );
            })}
          </View>
        </View>
      ))}

      <Heading>Achievements</Heading>
      <Card>
        {ACHIEVEMENTS.map((a) => {
          const p = a.progress(stats);
          const reward = COSMETICS.find((c) => c.unlockedBy === a.id);
          return (
            <View key={a.id} style={styles.achievement}>
              <Row style={styles.between}>
                <Text style={[styles.achievementTitle, { color: p >= 1 ? palette.text : palette.muted }]}>
                  {a.title}
                </Text>
                {p >= 1 ? <Badge label="DONE" color={palette.correct} /> : <Meta>{Math.round(p * 100)}%</Meta>}
              </Row>
              <Meta>
                {a.description}
                {reward ? ` Unlocks: ${reward.name.toLowerCase()}.` : ''}
              </Meta>
              <ProgressBar value={p} color={p >= 1 ? palette.correct : palette.accent} style={styles.achievementBar} />
            </View>
          );
        })}
      </Card>
    </Screen>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  hero: { alignItems: 'center', gap: spacing.xs },
  name: { fontSize: 22, fontWeight: '700', marginTop: spacing.s },
  nameInput: {
    fontSize: 22,
    fontWeight: '700',
    borderBottomWidth: 2,
    paddingVertical: 4,
    minWidth: 160,
    textAlign: 'center',
    marginTop: spacing.s,
  },
  level: { fontSize: 15, fontWeight: '700' },
  bar: { width: '100%', marginTop: spacing.xs },
  stageRow: { alignItems: 'flex-start', paddingVertical: spacing.xs },
  stageDot: { width: 12, height: 12, borderRadius: 6, marginTop: 4 },
  stageName: { fontSize: 15, fontWeight: '600' },
  section: { gap: spacing.s },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: spacing.s },
  item: { width: 104, padding: spacing.s, borderRadius: 12, alignItems: 'center', gap: 2 },
  itemName: { fontSize: 13, fontWeight: '600' },
  itemMeta: { fontSize: 11, textAlign: 'center' },
  achievement: { gap: 4, paddingVertical: spacing.xs },
  between: { justifyContent: 'space-between' },
  achievementTitle: { fontSize: 15, fontWeight: '600' },
  achievementBar: { height: 5 },
});
