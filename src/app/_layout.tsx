import { Link, Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { Pressable, StyleSheet, Text } from 'react-native';

import { usePalette } from '@/theme';

export default function RootLayout() {
  const palette = usePalette();

  /** A page opened directly (a shared link on the web) has no history, so it gets a Home link instead of a back arrow. */
  const inner = {
    headerBackVisible: true,
    headerLeft: ({ canGoBack }: { canGoBack?: boolean }) => (canGoBack ? null : <HeaderLink href="/" label="Home" />),
  };

  return (
    <>
      <StatusBar style="auto" />
      <Stack
        screenOptions={{
          headerStyle: { backgroundColor: palette.card },
          headerTintColor: palette.text,
          headerTitleStyle: { fontWeight: '600' },
          headerShadowVisible: false,
          contentStyle: { backgroundColor: palette.background },
          headerBackButtonDisplayMode: 'minimal',
        }}
      >
        <Stack.Screen
          name="index"
          options={{
            title: 'FE Electrical Exam Prep',
            headerRight: () => <HeaderLink href="/settings" label="Settings" />,
          }}
        />
        <Stack.Screen name="area/[id]" options={{ title: 'Area', ...inner }} />
        <Stack.Screen name="question/[id]" options={{ title: 'Question', ...inner }} />
        <Stack.Screen name="exam/index" options={{ title: 'Mock exam', ...inner }} />
        <Stack.Screen name="exam/run" options={{ title: 'Exam', headerShown: false, gestureEnabled: false }} />
        <Stack.Screen name="exam/result/[id]" options={{ title: 'Results', ...inner }} />
        <Stack.Screen name="pro" options={{ title: 'Pro', ...inner }} />
        <Stack.Screen name="settings" options={{ title: 'Settings', ...inner }} />
      </Stack>
    </>
  );
}

function HeaderLink({ href, label }: { href: '/' | '/settings' | '/pro'; label: string }) {
  const palette = usePalette();
  return (
    <Link href={href} asChild>
      <Pressable accessibilityRole="link" hitSlop={8}>
        <Text style={[styles.headerLink, { color: palette.accent }]}>{label}</Text>
      </Pressable>
    </Link>
  );
}

const styles = StyleSheet.create({
  headerLink: { fontSize: 16, fontWeight: '600', paddingHorizontal: 4 },
});
