import type { ReactNode } from 'react';
import {
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
  type PressableProps,
  type StyleProp,
  type TextProps,
  type TextStyle,
  type ViewStyle,
} from 'react-native';

import { MAX_CONTENT_WIDTH, spacing, tint, usePalette } from '@/theme';

/** Scrolling screen body, centred in a readable column on wide screens. */
export function Screen({
  children,
  style,
  scroll = true,
}: {
  children: ReactNode;
  style?: StyleProp<ViewStyle>;
  scroll?: boolean;
}) {
  if (!scroll) {
    return <View style={[styles.column, styles.flex, style]}>{children}</View>;
  }
  return (
    <ScrollView contentContainerStyle={[styles.column, style]} keyboardShouldPersistTaps="handled">
      {children}
    </ScrollView>
  );
}

export function Card({ children, style }: { children: ReactNode; style?: StyleProp<ViewStyle> }) {
  const palette = usePalette();
  return (
    <View style={[styles.card, { backgroundColor: palette.card, borderColor: palette.border }, style]}>{children}</View>
  );
}

export function Title({ children, style }: { children: ReactNode; style?: StyleProp<TextStyle> }) {
  const palette = usePalette();
  return <Text style={[styles.title, { color: palette.text }, style]}>{children}</Text>;
}

export function Heading({ children, style }: { children: ReactNode; style?: StyleProp<TextStyle> }) {
  const palette = usePalette();
  return <Text style={[styles.heading, { color: palette.text }, style]}>{children}</Text>;
}

export function Body({ children, style, muted, ...rest }: TextProps & { muted?: boolean }) {
  const palette = usePalette();
  return (
    <Text style={[styles.body, { color: muted ? palette.muted : palette.text }, style]} {...rest}>
      {children}
    </Text>
  );
}

export function Meta({ children, style, ...rest }: TextProps) {
  const palette = usePalette();
  return (
    <Text style={[styles.meta, { color: palette.muted }, style]} {...rest}>
      {children}
    </Text>
  );
}

export function Button({
  title,
  kind = 'primary',
  style,
  disabled,
  ...rest
}: PressableProps & { title: string; kind?: 'primary' | 'secondary' | 'danger'; style?: StyleProp<ViewStyle> }) {
  const palette = usePalette();
  const background = kind === 'primary' ? palette.accent : kind === 'danger' ? tint(palette.wrong) : palette.cardAlt;
  const color = kind === 'primary' ? palette.onAccent : kind === 'danger' ? palette.wrong : palette.text;
  return (
    <Pressable
      accessibilityRole="button"
      disabled={disabled}
      style={({ pressed }) => [
        styles.button,
        { backgroundColor: background, opacity: disabled ? 0.45 : pressed ? 0.8 : 1 },
        style,
      ]}
      {...rest}
    >
      <Text style={[styles.buttonText, { color }]}>{title}</Text>
    </Pressable>
  );
}

export function Badge({ label, color }: { label: string; color?: string }) {
  const palette = usePalette();
  const c = color ?? palette.accent;
  return (
    <View style={[styles.badge, { backgroundColor: tint(c) }]}>
      <Text style={[styles.badgeText, { color: c }]}>{label}</Text>
    </View>
  );
}

export function ProgressBar({ value, color, style }: { value: number; color?: string; style?: StyleProp<ViewStyle> }) {
  const palette = usePalette();
  const pct = Math.max(0, Math.min(1, value));
  return (
    <View style={[styles.track, { backgroundColor: palette.cardAlt }, style]}>
      <View style={[styles.fill, { width: `${pct * 100}%`, backgroundColor: color ?? palette.accent }]} />
    </View>
  );
}

export function Row({ children, style }: { children: ReactNode; style?: StyleProp<ViewStyle> }) {
  return <View style={[styles.row, style]}>{children}</View>;
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  column: {
    width: '100%',
    maxWidth: MAX_CONTENT_WIDTH,
    alignSelf: 'center',
    padding: spacing.m,
    gap: spacing.m,
  },
  card: {
    padding: spacing.m,
    borderRadius: 14,
    borderWidth: StyleSheet.hairlineWidth,
    gap: spacing.s,
  },
  title: { fontSize: 26, fontWeight: '700', letterSpacing: -0.3 },
  heading: { fontSize: 17, fontWeight: '700' },
  body: { fontSize: 15, lineHeight: 22 },
  meta: { fontSize: 13, lineHeight: 18 },
  button: {
    paddingVertical: 14,
    paddingHorizontal: spacing.m,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
  },
  buttonText: { fontSize: 16, fontWeight: '600' },
  badge: { paddingHorizontal: 8, paddingVertical: 3, borderRadius: 999, alignSelf: 'flex-start' },
  badgeText: { fontSize: 12, fontWeight: '700', letterSpacing: 0.3 },
  track: { height: 8, borderRadius: 999, overflow: 'hidden' },
  fill: { height: '100%', borderRadius: 999 },
  row: { flexDirection: 'row', alignItems: 'center', gap: spacing.s },
});
