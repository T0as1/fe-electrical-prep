import { router } from 'expo-router';
import type { Metadata } from 'expo-router/server';
import { StyleSheet, View } from 'react-native';

import { FREE_TOTAL, QUESTIONS, SHOWS_DRAFTS } from '@/data/bank';
import { CHAPTER_TOTAL } from '@/data/chapters';
import { GameCard } from '@/game/GameCard';
import { TodayCard } from '@/home/TodayCard';
import { useEntitlement } from '@/pro/entitlements';
import { overallProgress, useProgress } from '@/store/progress';
import { spacing, usePalette } from '@/theme';
import { Badge, Meta, Row, Screen, TextLink, Title } from '@/ui';

export function generateMetadata(): Metadata {
  return {
    title: 'FE Electrical Exam Prep: practice questions and mock exams',
    description:
      'Original practice questions and timed mock exams for the FE Electrical and Computer exam, with worked explanations. The first chapter of every course and 30 practice questions free, no account needed.',
  };
}

/**
 * The Today tab: what to do now (the daily mix, what is due for review, where
 * to continue) and the robot. The subjects live in the Learn tab and the
 * exams in the Exam tab, so this screen stays short.
 */
export default function TodayScreen() {
  const palette = usePalette();
  const progress = useProgress();
  const { pro } = useEntitlement();
  const overall = overallProgress(progress);
  const accuracy = overall.answered ? Math.round((overall.correct / overall.answered) * 100) : null;
  const lastExam = progress.exams[0];

  return (
    <Screen>
      <View style={styles.hero}>
        <Title>Practice for the FE Electrical and Computer exam</Title>
        <Meta>
          {QUESTIONS.length} original questions in {CHAPTER_TOTAL} chapters across all 17 areas, each with a worked
          explanation.
          {pro ? ' Pro: everything is open.' : ` ${FREE_TOTAL} are free.`}
        </Meta>
        {!pro && <TextLink label="See what Pro opens" onPress={() => router.push('/pro')} />}
        {SHOWS_DRAFTS && (
          <Row>
            <Badge label="BETA" color={palette.warn} />
            <Meta style={styles.flex}>
              Questions are still being reviewed. Spot a mistake? Use Report a problem under any explanation.
            </Meta>
          </Row>
        )}
      </View>

      <TodayCard progress={progress} pro={pro} />

      <GameCard progress={progress} />

      <Meta style={styles.stats}>
        {overall.answered} of {overall.total} questions answered
        {accuracy === null ? '' : ` · ${accuracy}% correct`}
        {lastExam ? ` · last mock exam ${lastExam.correct} of ${lastExam.questionIds.length}` : ''}
      </Meta>
      <Meta style={styles.footer}>Not affiliated with or endorsed by NCEES. All questions are original.</Meta>
    </Screen>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  hero: { gap: spacing.s },
  stats: { textAlign: 'center' },
  footer: { textAlign: 'center', marginTop: spacing.m },
});
