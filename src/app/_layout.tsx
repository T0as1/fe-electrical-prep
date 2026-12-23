import { Stack, type Href } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

import { displayFont, usePalette } from '@/theme';
import { HeaderLink } from '@/ui/HeaderLink';

/**
 * The app is four tabs (Today, Learn, Exam, Volt) with the focused screens
 * (an area, a question, a running exam, results, Pro, Settings) pushed on
 * top of them, full-screen, so the tab bar never competes with a question.
 */
export default function RootLayout() {
  const palette = usePalette();

  /** A page opened directly (a shared link on the web) has no history to go back through, so every inner screen carries a link out. */
  const inner = (href: Href, label: string) => ({ headerRight: () => <HeaderLink href={href} label={label} /> });

  return (
    <>
      <StatusBar style="auto" />
      <Stack
        screenOptions={{
          headerStyle: { backgroundColor: palette.card },
          headerTintColor: palette.text,
          headerTitleStyle: { fontWeight: '700', fontFamily: displayFont },
          headerShadowVisible: false,
          contentStyle: { backgroundColor: palette.background },
          headerBackButtonDisplayMode: 'minimal',
        }}
      >
        <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
        <Stack.Screen name="area/[id]" options={{ title: 'Area', ...inner('/learn', 'Learn') }} />
        <Stack.Screen name="question/[id]" options={{ title: 'Question', ...inner('/learn', 'Learn') }} />
        <Stack.Screen name="lesson/[area]/[chapter]" options={{ title: 'Lesson', ...inner('/learn', 'Learn') }} />
        <Stack.Screen name="quiz/[area]/[chapter]" options={{ title: 'Quiz', ...inner('/learn', 'Learn') }} />
        <Stack.Screen name="exam/run" options={{ title: 'Exam', headerShown: false, gestureEnabled: false }} />
        <Stack.Screen name="exam/result/[id]" options={{ title: 'Results', ...inner('/exam', 'Exams') }} />
        <Stack.Screen name="pro" options={{ title: 'Pro', ...inner('/', 'Home') }} />
        <Stack.Screen name="settings" options={{ title: 'Settings', ...inner('/', 'Home') }} />
      </Stack>
    </>
  );
}
