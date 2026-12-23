import { router } from 'expo-router';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { AREA_BY_ID, type AreaId } from '@/data/areas';
import { chapterOf, countsByArea, isFreeQuestion, questionById, questionsInArea } from '@/data/bank';
import {
  DAILY_SIZE,
  averagePace,
  dailyDone,
  dueReviews,
  useDailyMix,
  weakestAreas,
  type Progress,
} from '@/store/progress';
import { startQueue } from '@/store/queue';
import { display, spacing, usePalette } from '@/theme';
import { Heading, Meta } from '@/ui';
import { dayKey } from '@/game/rules';

/** Where to pick up: the next open, unanswered question in the area practised most recently. */
export function continuePoint(
  progress: Progress,
  pro: boolean,
): { areaId: AreaId; questionId: string; done: number; open: number } | null {
  let latest: { id: string; at: string } | null = null;
  for (const [id, a] of Object.entries(progress.answers)) {
    if (!latest || a.at > latest.at) latest = { id, at: a.at };
  }
  const areaId = latest ? questionById(latest.id)?.area : undefined;
  const order: AreaId[] = areaId ? [areaId] : [];
  for (const a of countsByArea()) if (a.area.id !== areaId) order.push(a.area.id);
  for (const candidate of order) {
    const open = questionsInArea(candidate).filter((q) => pro || isFreeQuestion(q.id));
    const next = open.find((q) => !progress.answers[q.id]);
    if (next) {
      const remaining = open.filter((q) => !progress.answers[q.id]).length;
      return { areaId: candidate, questionId: next.id, done: open.length - remaining, open: open.length };
    }
  }
  return null;
}

function clock(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.round(seconds % 60);
  return `${m}:${String(s).padStart(2, '0')}`;
}

/**
 * The home screen's plan for today: the daily mix, what is due for spaced
 * review, and where to continue. The first thing still to do is highlighted.
 */
export function TodayCard({ progress, pro }: { progress: Progress; pro: boolean }) {
  const palette = usePalette();
  const daily = useDailyMix(progress, pro);
  const today = dayKey();
  const done = dailyDone(progress, daily, today);
  const due = dueReviews(progress, pro, today);
  const resume = continuePoint(progress, pro);
  const resumeQuestion = resume ? questionById(resume.questionId) : undefined;
  const resumeChapter = resumeQuestion ? chapterOf(resumeQuestion) : undefined;
  const weak = weakestAreas(progress);
  const pace = averagePace(progress);

  const startDaily = () => {
    const first = daily.find((id) => {
      const a = progress.answers[id];
      return !(a && dayKey(new Date(a.at)) === today);
    });
    if (!first) return;
    startQueue('daily', `Daily ${DAILY_SIZE}`, daily);
    router.push({ pathname: '/question/[id]', params: { id: first, mode: 'queue' } });
  };
  const startReview = () => {
    const ids = due.slice(0, 20);
    startQueue('review', 'Review', ids);
    router.push({ pathname: '/question/[id]', params: { id: ids[0], mode: 'queue' } });
  };

  const dailyFinished = daily.length > 0 && done >= daily.length;
  const rows: RowSpec[] = [
    {
      key: 'daily',
      title: dailyFinished
        ? `Daily ${DAILY_SIZE} done`
        : done > 0
          ? `Continue Daily ${DAILY_SIZE}`
          : `Daily ${DAILY_SIZE}`,
      detail: dailyFinished
        ? `${dailyRight(progress, daily, today)} of ${daily.length} right. New mix tomorrow.`
        : done > 0
          ? `${done} of ${daily.length} done · a mix from every area`
          : 'Ten questions in exam proportions, a fresh set each day',
      onPress: dailyFinished || daily.length === 0 ? undefined : startDaily,
      done: dailyFinished,
    },
    {
      key: 'review',
      title: due.length > 0 ? `Review ${due.length} due` : 'Nothing due for review',
      detail:
        due.length > 0
          ? 'Misses first, then the longest overdue. Each comes back later if you get it.'
          : 'Answered questions come back after 1, 3, 7, 14, 30 and 60 days.',
      onPress: due.length > 0 ? startReview : undefined,
      done: due.length === 0,
    },
    {
      key: 'continue',
      title: resume
        ? progress.answers && Object.keys(progress.answers).length
          ? 'Continue'
          : 'Start practising'
        : 'All open questions answered',
      detail: resume
        ? `${AREA_BY_ID[resume.areaId].name}${resumeChapter ? ` · Chapter ${resumeChapter.chapter.number}: ${resumeChapter.chapter.title}` : ''} · ${resume.done} of ${resume.open} done`
        : 'Pro opens the rest of the bank.',
      onPress: resume
        ? () => router.push({ pathname: '/question/[id]', params: { id: resume.questionId } })
        : undefined,
      done: !resume,
    },
  ];
  const highlight = rows.find((r) => r.onPress)?.key;

  return (
    <View style={[styles.card, { backgroundColor: palette.card, borderColor: palette.border }]}>
      <View style={styles.head}>
        <Heading>Today</Heading>
        {pace !== null && <Meta>Your pace {clock(pace)} a question</Meta>}
      </View>
      {rows.map((row, index) => {
        const primary = row.key === highlight;
        return (
          <Pressable
            key={row.key}
            accessibilityRole="button"
            accessibilityState={{ disabled: !row.onPress }}
            disabled={!row.onPress}
            onPress={row.onPress}
            style={({ pressed }) => [
              styles.row,
              index > 0 && { borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: palette.border },
              primary && { backgroundColor: palette.accent, borderRadius: 12 },
              { opacity: pressed ? 0.8 : 1 },
            ]}
          >
            <View
              style={[
                styles.mark,
                {
                  backgroundColor: row.done ? palette.correct : primary ? palette.onAccent : palette.cardAlt,
                  borderColor: primary ? palette.onAccent : palette.border,
                },
              ]}
            >
              {row.done && <Text style={[styles.tick, { color: palette.onAccent }]}>✓</Text>}
            </View>
            <View style={styles.text}>
              <Text style={[styles.title, display('700'), { color: primary ? palette.onAccent : palette.text }]}>
                {row.title}
              </Text>
              <Text style={[styles.detail, { color: primary ? palette.onAccent : palette.muted }]}>{row.detail}</Text>
            </View>
            {row.onPress && (
              <Text style={[styles.arrow, display('700'), { color: primary ? palette.onAccent : palette.muted }]}>
                →
              </Text>
            )}
          </Pressable>
        );
      })}
      {weak.length > 0 && (
        <Meta style={styles.weak}>
          Weak spots:{' '}
          {weak.map((w) => `${AREA_BY_ID[w.area].name} ${Math.round((w.correct / w.answered) * 100)}%`).join(' · ')}
        </Meta>
      )}
    </View>
  );
}

type RowSpec = { key: string; title: string; detail: string; onPress?: () => void; done: boolean };

function dailyRight(progress: Progress, ids: readonly string[], today: string): number {
  return ids.filter((id) => {
    const a = progress.answers[id];
    return a && a.correct && dayKey(new Date(a.at)) === today;
  }).length;
}

const styles = StyleSheet.create({
  card: { borderRadius: 16, borderWidth: StyleSheet.hairlineWidth, padding: spacing.xs, paddingTop: spacing.m },
  head: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'baseline',
    paddingHorizontal: spacing.m - spacing.xs,
    paddingBottom: spacing.s,
    flexWrap: 'wrap',
    gap: spacing.s,
  },
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.m,
    paddingVertical: 12,
    paddingHorizontal: spacing.m - spacing.xs,
  },
  mark: { width: 22, height: 22, borderRadius: 11, borderWidth: 1.5, alignItems: 'center', justifyContent: 'center' },
  tick: { fontSize: 13, fontWeight: '800' },
  text: { flex: 1, gap: 2 },
  title: { fontSize: 16, lineHeight: 21 },
  detail: { fontSize: 13, lineHeight: 18 },
  arrow: { fontSize: 22 },
  weak: { paddingHorizontal: spacing.m - spacing.xs, paddingVertical: spacing.s },
});
