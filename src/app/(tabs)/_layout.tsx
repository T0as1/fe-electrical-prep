import { Tabs } from 'expo-router';
import { Platform, type ColorValue } from 'react-native';

import { useProgress } from '@/store/progress';
import { displayFont, usePalette } from '@/theme';
import { HeaderLink } from '@/ui/HeaderLink';
import { TabIcon, type TabIconName } from '@/ui/TabIcon';
import { useViewportWidth } from '@/ui/useViewportWidth';

/** Widest a tab gets on the web; the bar centres the four of them on a wide window. */
const TAB_WIDTH = 170;

/** The tab bar hands each icon its tint and whether the tab is focused. */
function icon(name: TabIconName) {
  const Icon = ({ color, focused }: { color: ColorValue; focused: boolean }) => (
    <TabIcon name={name} color={String(color)} focused={focused} />
  );
  Icon.displayName = `TabIcon(${name})`;
  return Icon;
}

export default function TabsLayout() {
  const palette = usePalette();
  const robotName = useProgress().robotName;
  const width = useViewportWidth();
  // On a wide window the four tabs sit together in the middle rather than spread across the whole bar.
  const side = width > 0 ? Math.max(0, Math.floor((width - 4 * TAB_WIDTH) / 2)) : 0;
  const bar = { backgroundColor: palette.card, borderTopColor: palette.border };
  return (
    <Tabs
      screenOptions={{
        headerStyle: { backgroundColor: palette.card },
        headerTintColor: palette.text,
        headerTitleStyle: { fontWeight: '700', fontFamily: displayFont },
        headerShadowVisible: false,
        sceneStyle: { backgroundColor: palette.background },
        tabBarActiveTintColor: palette.accent,
        tabBarInactiveTintColor: palette.muted,
        // On the web the bar has a fixed height; on phones the navigator adds the safe area below it.
        tabBarStyle: Platform.OS === 'web' ? { ...bar, height: 58, paddingBottom: 6, paddingTop: 6, paddingHorizontal: side } : bar,
        tabBarLabelStyle: { fontFamily: displayFont, fontWeight: '600', fontSize: 11 },
      }}
    >
      <Tabs.Screen
        name="index"
        options={{
          title: 'Today',
          headerTitle: 'FE Electrical Exam Prep',
          tabBarIcon: icon('today'),
          headerRight: () => <HeaderLink href="/settings" label="Settings" />,
        }}
      />
      <Tabs.Screen name="learn" options={{ title: 'Learn', tabBarIcon: icon('learn') }} />
      <Tabs.Screen name="exam" options={{ title: 'Exam', headerTitle: 'Mock exams', tabBarIcon: icon('exam') }} />
      <Tabs.Screen name="robot" options={{ title: robotName, headerTitle: 'Your robot', tabBarIcon: icon('robot') }} />
    </Tabs>
  );
}
