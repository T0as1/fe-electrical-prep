import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

import { usePalette } from '@/theme';

export default function RootLayout() {
  const palette = usePalette();
  return (
    <>
      <StatusBar style="auto" />
      <Stack
        screenOptions={{
          headerStyle: { backgroundColor: palette.card },
          headerTintColor: palette.text,
          headerTitleStyle: { fontWeight: '600' },
          contentStyle: { backgroundColor: palette.background },
        }}
      >
        <Stack.Screen name="index" options={{ title: 'FE Electrical Exam Prep' }} />
        <Stack.Screen name="area/[id]" options={{ title: 'Area' }} />
        <Stack.Screen name="question/[id]" options={{ title: 'Question' }} />
      </Stack>
    </>
  );
}
