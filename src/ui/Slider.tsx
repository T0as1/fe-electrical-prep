import { useMemo, useState } from 'react';
import { PanResponder, Pressable, StyleSheet, Text, View, type LayoutChangeEvent } from 'react-native';

import { display, spacing, usePalette } from '@/theme';

/**
 * A labelled slider for the playgrounds: drag the track, or tap − and +
 * for exact steps (which also makes it work from a keyboard on the web).
 * Works the same on the phone and in the browser; no native module needed.
 */
export function Slider({
  label,
  value,
  min,
  max,
  step = 1,
  unit = '',
  onChange,
  color,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  unit?: string;
  onChange: (value: number) => void;
  color?: string;
}) {
  const palette = usePalette();
  const accent = color ?? palette.accent;
  const [width, setWidth] = useState(0);
  const clamp = (v: number) => Math.min(max, Math.max(min, Math.round(v / step) * step));
  // Rebuilt whenever the track width or the range changes, so a drag always maps to the current geometry.
  const responder = useMemo(() => {
    const fromX = (x: number) => {
      const v = min + (x / Math.max(1, width)) * (max - min);
      return Math.min(max, Math.max(min, Math.round(v / step) * step));
    };
    return PanResponder.create({
      onStartShouldSetPanResponder: () => true,
      onMoveShouldSetPanResponder: () => true,
      onPanResponderGrant: (e) => onChange(fromX(e.nativeEvent.locationX)),
      onPanResponderMove: (e) => onChange(fromX(e.nativeEvent.locationX)),
    });
  }, [width, min, max, step, onChange]);
  const onLayout = (e: LayoutChangeEvent) => setWidth(e.nativeEvent.layout.width);
  const pct = (value - min) / (max - min);
  const shown = `${Number.isInteger(value) ? value : value.toFixed(1)}${unit ? ` ${unit}` : ''}`;

  return (
    <View style={styles.wrap}>
      <View style={styles.head}>
        <Text style={[styles.label, { color: palette.muted }]}>{label}</Text>
        <Text style={[styles.value, { color: accent }]}>{shown}</Text>
      </View>
      <View style={styles.row}>
        <StepButton label="−" onPress={() => onChange(clamp(value - step))} disabled={value <= min} />
        <View
          style={styles.track}
          onLayout={onLayout}
          accessibilityRole="adjustable"
          accessibilityLabel={label}
          accessibilityValue={{ min, max, now: value, text: shown }}
          accessibilityActions={[{ name: 'increment' }, { name: 'decrement' }]}
          onAccessibilityAction={(e) =>
            onChange(clamp(value + (e.nativeEvent.actionName === 'increment' ? step : -step)))
          }
          {...responder.panHandlers}
        >
          <View style={[styles.rail, { backgroundColor: palette.cardAlt }]} />
          <View style={[styles.fill, { backgroundColor: accent, width: width * pct }]} />
          <View style={[styles.thumb, { left: Math.max(0, width * pct - 11), borderColor: accent, backgroundColor: palette.card }]} />
        </View>
        <StepButton label="+" onPress={() => onChange(clamp(value + step))} disabled={value >= max} />
      </View>
    </View>
  );
}

function StepButton({ label, onPress, disabled }: { label: string; onPress: () => void; disabled: boolean }) {
  const palette = usePalette();
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label === '+' ? 'Increase' : 'Decrease'}
      disabled={disabled}
      onPress={onPress}
      hitSlop={6}
      style={({ pressed }) => [
        styles.stepButton,
        { backgroundColor: palette.cardAlt, opacity: disabled ? 0.35 : pressed ? 0.7 : 1 },
      ]}
    >
      <Text style={[styles.stepText, { color: palette.text }]}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  wrap: { gap: 4 },
  head: { flexDirection: 'row', justifyContent: 'space-between' },
  label: { fontSize: 13, fontWeight: '600' },
  value: { ...display('700'), fontSize: 15 },
  row: { flexDirection: 'row', alignItems: 'center', gap: spacing.s },
  track: { flex: 1, height: 32, justifyContent: 'center' },
  rail: { height: 6, borderRadius: 3 },
  fill: { position: 'absolute', left: 0, height: 6, borderRadius: 3 },
  thumb: { position: 'absolute', width: 22, height: 22, borderRadius: 11, borderWidth: 2.5 },
  stepButton: { width: 32, height: 32, borderRadius: 16, alignItems: 'center', justifyContent: 'center' },
  stepText: { fontSize: 18, fontWeight: '700', lineHeight: 20 },
});
