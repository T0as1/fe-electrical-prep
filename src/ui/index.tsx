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

import { MAX_CONTENT_WIDTH, display, spacing, tint, usePalette } from '@/theme';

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

export function Title({ children, style, ...rest }: TextProps & { style?: StyleProp<TextStyle> }) {
  const palette = usePalette();
  return (
    <Text accessibilityRole="header" style={[styles.title, display('700'), { color: palette.text }, style]} {...rest}>
      {children}
    </Text>
  );
}

export function Heading({ children, style, ...rest }: TextProps & { style?: StyleProp<TextStyle> }) {
  const palette = usePalette();
  return (
    <Text accessibilityRole="header" style={[styles.heading, display('700'), { color: palette.text }, style]} {...rest}>
      {children}
    </Text>
  );
}

/** A large figure with a small label under it: level, score, streak. */
export function Stat({ value, label, color }: { value: string | number; label: string; color?: string }) {
  const palette = usePalette();
  return (
    <View style={styles.stat}>
      <Text style={[styles.statValue, display('700'), { color: color ?? palette.text }]}>{value}</Text>
      <Text style={[styles.meta, { color: palette.muted }]}>{label}</Text>
    </View>
  );
}

/** One of a row of filter chips; the selected one is filled. */
export function Chip({
  label,
  selected,
  onPress,
  count,
}: {
  label: string;
  selected: boolean;
  onPress: () => void;
  count?: number;
}) {
  const palette = usePalette();
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ selected }}
      onPress={onPress}
      style={({ pressed }) => [
        styles.chip,
        {
          backgroundColor: selected ? palette.text : palette.card,
          borderColor: selected ? palette.text : palette.border,
          opacity: pressed ? 0.7 : 1,
        },
      ]}
    >
      <Text style={[styles.chipText, { color: selected ? palette.background : palette.text }]}>
        {label}
        {count === undefined ? '' : ` ${count}`}
      </Text>
    </Pressable>
  );
}

/** An inline text link, for secondary actions such as reporting a problem. */
export function TextLink({
  label,
  onPress,
  style,
}: {
  label: string;
  onPress: () => void;
  style?: StyleProp<TextStyle>;
}) {
  const palette = usePalette();
  return (
    <Pressable accessibilityRole="link" onPress={onPress} hitSlop={6} style={styles.linkPress}>
      <Text style={[styles.link, { color: palette.accent }, style]}>{label}</Text>
    </Pressable>
  );
}

/** A keyboard-key hint, shown on the web only. */
export function Kbd({ children }: { children: string }) {
  const palette = usePalette();
  return (
    <View style={[styles.kbd, { borderColor: palette.border, backgroundColor: palette.cardAlt }]}>
      <Text style={[styles.kbdText, { color: palette.muted }]}>{children}</Text>
    </View>
  );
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
  title: { fontSize: 28, lineHeight: 34, letterSpacing: -0.5 },
  heading: { fontSize: 18, lineHeight: 24, letterSpacing: -0.2 },
  stat: { alignItems: 'center', gap: 2, minWidth: 72 },
  statValue: { fontSize: 28, lineHeight: 32, letterSpacing: -0.5 },
  chip: { paddingHorizontal: 12, paddingVertical: 7, borderRadius: 999, borderWidth: 1 },
  chipText: { fontSize: 14, fontWeight: '600' },
  linkPress: { alignSelf: 'flex-start' },
  link: { fontSize: 14, fontWeight: '600', textDecorationLine: 'underline' },
  kbd: {
    paddingHorizontal: 6,
    paddingVertical: 1,
    borderRadius: 5,
    borderWidth: StyleSheet.hairlineWidth,
    borderBottomWidth: 2,
  },
  kbdText: { fontSize: 11, fontWeight: '700' },
  body: { fontSize: 15, lineHeight: 22 },
  meta: { fontSize: 13, lineHeight: 18 },
  button: {
    paddingVertical: 14,
    paddingHorizontal: spacing.m,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
  },
  buttonText: { fontSize: 16, fontWeight: '700', letterSpacing: 0.1 },
  badge: { paddingHorizontal: 8, paddingVertical: 3, borderRadius: 999, alignSelf: 'flex-start' },
  badgeText: { fontSize: 12, fontWeight: '700', letterSpacing: 0.3 },
  track: { height: 8, borderRadius: 999, overflow: 'hidden' },
  fill: { height: '100%', borderRadius: 999 },
  row: { flexDirection: 'row', alignItems: 'center', gap: spacing.s },
});
