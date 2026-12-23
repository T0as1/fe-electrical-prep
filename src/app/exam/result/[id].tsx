import { router, useLocalSearchParams } from 'expo-router';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { AREA_BY_ID } from '@/data/areas';
import { questionById } from '@/data/bank';
import { CountUp } from '@/game/Feedback';
import { Robot } from '@/game/Robot';
import { levelForXp, stageForLevel } from '@/game/rules';
import { equippedCosmetics, examXp, useProgress, useProgressLoaded } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { Button, Card, Heading, Meta, ProgressBar, Row, Screen } from '@/ui';
import { LETTERS } from '@/ui/Options';

export default function ExamResultScreen() {
  const palette = usePalette();
  const { id, timedOut } = useLocalSearchParams<{ id: string; timedOut?: string }>();
  const progress = useProgress();
  const loaded = useProgressLoaded();
  const exam = progress.exams.find((e) => e.id === id);

  if (!exam) {
    return (
      <Screen>
        <Meta>{loaded ? 'No such exam.' : 'Loading…'}</Meta>
      </Screen>
    );
  }

  const total = exam.questionIds.length;
  const pct = Math.round((exam.correct / total) * 100);
  const blank = exam.picks.filter((p) => p === null).length;
  const minutes = Math.round(exam.usedSeconds / 60);
  const verdictColor = pct >= 70 ? palette.correct : pct >= 50 ? palette.warn : palette.wrong;

  return (
    <Screen>
      <Card>
        <Meta>{timedOut === '1' ? 'Time ran out, so the exam was submitted as it stood.' : 'Exam submitted.'}</Meta>
        <Row style={styles.scoreRow}>
          <CountUp to={pct} style={[styles.pct, { color: verdictColor }]} />
          <View style={styles.flex}>
            <Heading>
              {exam.correct} of {total} correct
            </Heading>
            <Meta>
              {blank ? `${blank} left blank · ` : ''}
              {minutes} min of {Math.round(exam.allowedSeconds / 60)} used · +{exam.xp ?? examXp(exam)} XP
            </Meta>
          </View>
          <Robot
            stage={stageForLevel(levelForXp(progress.xp))}
            cosmetics={equippedCosmetics(progress)}
            size={64}
            mood={pct >= 70 ? 'happy' : 'sad'}
            animate={false}
          />
        </Row>
        <Meta>
          {pct >= 70
            ? 'Strong. Keep the weak areas below warm and this pace will carry.'
            : pct >= 50
              ? 'On the way. The areas with the shortest bars below are where the next points are.'
              : 'A rough one, which is what practice exams are for. Review every miss below before the next attempt.'}
        </Meta>
      </Card>

      <Heading>By area</Heading>
      <Card>
        {exam.byArea.map((row) => {
          const share = row.correct / row.asked;
          return (
            <View key={row.area} style={styles.areaRow}>
              <Row style={styles.between}>
                <Text style={[styles.areaName, { color: palette.text }]}>{AREA_BY_ID[row.area].name}</Text>
                <Meta>
                  {row.correct}/{row.asked}
                </Meta>
              </Row>
              <ProgressBar
                value={share}
                color={share >= 0.7 ? palette.correct : share >= 0.5 ? palette.warn : palette.wrong}
              />
            </View>
          );
        })}
      </Card>

      <Heading>Every question</Heading>
      <Meta>Tap one to see the explanation and what you picked.</Meta>
      <View style={styles.list}>
        {exam.questionIds.map((qid, i) => {
          const q = questionById(qid);
          if (!q) return null;
          const p = exam.picks[i];
          const right = p === q.answer;
          const color = right ? palette.correct : p === null ? palette.warn : palette.wrong;
          return (
            <Pressable
              key={qid}
              accessibilityRole="link"
              onPress={() =>
                router.push({ pathname: '/question/[id]', params: { id: qid, picked: p === null ? '' : String(p) } })
              }
              style={({ pressed }) => [
                styles.qRow,
                { backgroundColor: palette.card, borderColor: palette.border, opacity: pressed ? 0.7 : 1 },
              ]}
            >
              <Text style={[styles.qMark, { color }]}>{right ? '✓' : p === null ? '–' : '✗'}</Text>
              <View style={styles.flex}>
                <Text style={[styles.qTitle, { color: palette.text }]}>
                  {i + 1}. {AREA_BY_ID[q.area].name} · {q.topic}
                </Text>
                <Meta>
                  {p === null ? 'Blank' : `You picked ${LETTERS[p]}`}
                  {right ? '' : ` · answer ${LETTERS[q.answer]}`}
                </Meta>
              </View>
            </Pressable>
          );
        })}
      </View>

      <Button title="Another exam" onPress={() => router.dismissTo('/exam')} />
      <Button title="Home" kind="secondary" onPress={() => router.dismissTo('/')} />
    </Screen>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  scoreRow: { gap: spacing.m },
  pct: { fontSize: 34, fontWeight: '800', letterSpacing: -0.5, minWidth: 86 },
  between: { justifyContent: 'space-between' },
  areaRow: { gap: spacing.xs, paddingVertical: spacing.xs },
  areaName: { fontSize: 14, fontWeight: '600', flex: 1 },
  list: { gap: spacing.s },
  qRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.m,
    padding: spacing.m,
    borderRadius: 14,
    borderWidth: StyleSheet.hairlineWidth,
  },
  qMark: { fontSize: 18, fontWeight: '800', width: 20, textAlign: 'center' },
  qTitle: { fontSize: 15, fontWeight: '600', textTransform: 'capitalize' },
});
