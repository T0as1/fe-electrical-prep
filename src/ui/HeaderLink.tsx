import { Link, type Href } from 'expo-router';
import { Pressable, StyleSheet, Text } from 'react-native';

import { usePalette } from '@/theme';

/** A text link in a screen header, for the way out of a page opened directly from a shared link. */
export function HeaderLink({ href, label }: { href: Href; label: string }) {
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
