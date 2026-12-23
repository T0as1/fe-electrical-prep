import { useEffect, useRef, useState, type ReactNode } from 'react';
import { StyleSheet, Text, View, type LayoutChangeEvent } from 'react-native';
import Svg, { Circle, Line, Path, Text as SvgText } from 'react-native-svg';

import { spacing, usePalette } from '@/theme';

export type Pt = { x: number; y: number };

/** Point at fraction t (0 to 1) along a closed polyline, measured by length. */
export function pointAt(pts: Pt[], t: number): Pt {
  const n = pts.length;
  const lengths: number[] = [];
  let total = 0;
  for (let i = 0; i < n; i += 1) {
    const a = pts[i];
    const b = pts[(i + 1) % n];
    const l = Math.hypot(b.x - a.x, b.y - a.y);
    lengths.push(l);
    total += l;
  }
  let d = ((t % 1) + 1) % 1 * total;
  for (let i = 0; i < n; i += 1) {
    if (d <= lengths[i] || i === n - 1) {
      const a = pts[i];
      const b = pts[(i + 1) % n];
      const f = lengths[i] === 0 ? 0 : d / lengths[i];
      return { x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f };
    }
    d -= lengths[i];
  }
  return pts[0];
}

/** Point at fraction t along an open segment. */
export function lerp(a: Pt, b: Pt, t: number): Pt {
  return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t };
}

/**
 * A clock that ticks once a frame while the component is mounted. Returns
 * the seconds elapsed; the sim derives everything else from that and from
 * its own state, so the animation never drifts between renders.
 */
export function useFrameClock(running = true): number {
  const [elapsed, setElapsed] = useState(0);
  const last = useRef<number | null>(null);
  useEffect(() => {
    if (!running) return undefined;
    let handle = 0;
    let alive = true;
    const step = (now: number) => {
      if (!alive) return;
      const dt = last.current === null ? 0 : Math.min(0.05, (now - last.current) / 1000);
      last.current = now;
      setElapsed((e) => e + dt);
      handle = requestAnimationFrame(step);
    };
    handle = requestAnimationFrame(step);
    return () => {
      alive = false;
      cancelAnimationFrame(handle);
      last.current = null;
    };
  }, [running]);
  return elapsed;
}

/** An SVG that fills its container's width and keeps its aspect ratio. */
export function Stage({ width, height, children }: { width: number; height: number; children: ReactNode }) {
  const [w, setW] = useState(0);
  const palette = usePalette();
  const onLayout = (e: LayoutChangeEvent) => setW(e.nativeEvent.layout.width);
  const shown = Math.min(w, 420);
  return (
    <View style={[styles.stage, { backgroundColor: palette.cardAlt }]} onLayout={onLayout}>
      {shown > 0 && (
        <Svg width={shown} height={(shown * height) / width} viewBox={`0 0 ${width} ${height}`}>
          {children}
        </Svg>
      )}
    </View>
  );
}

/** A resistor zigzag drawn along a segment. */
export function Resistor({ a, b, color }: { a: Pt; b: Pt; color: string }) {
  const len = Math.hypot(b.x - a.x, b.y - a.y);
  const ux = (b.x - a.x) / len;
  const uy = (b.y - a.y) / len;
  const nx = -uy;
  const ny = ux;
  const body = 36;
  const amp = 6;
  const s = lerp(a, b, (len / 2 - body / 2) / len);
  const e = lerp(a, b, (len / 2 + body / 2) / len);
  const zig = 6;
  let d = `M ${a.x} ${a.y} L ${s.x} ${s.y}`;
  for (let i = 1; i <= zig; i += 1) {
    const f = (i - 0.5) / zig;
    const p = lerp(s, e, f);
    const side = i % 2 === 0 ? 1 : -1;
    d += ` L ${p.x + nx * amp * side} ${p.y + ny * amp * side}`;
  }
  d += ` L ${e.x} ${e.y} L ${b.x} ${b.y}`;
  return <Path d={d} stroke={color} strokeWidth={2} fill="none" strokeLinejoin="round" strokeLinecap="round" />;
}

/** A battery on a segment; its + terminal is at `b`. */
export function Battery({ a, b, color, label }: { a: Pt; b: Pt; color: string; label?: string }) {
  const m = lerp(a, b, 0.5);
  const len = Math.hypot(b.x - a.x, b.y - a.y);
  const ux = (b.x - a.x) / len;
  const uy = (b.y - a.y) / len;
  const r = 12;
  return (
    <>
      <Line x1={a.x} y1={a.y} x2={m.x - ux * r} y2={m.y - uy * r} stroke={color} strokeWidth={2} />
      <Circle cx={m.x} cy={m.y} r={r} stroke={color} strokeWidth={2} fill="none" />
      <Line x1={m.x + ux * r} y1={m.y + uy * r} x2={b.x} y2={b.y} stroke={color} strokeWidth={2} />
      <SvgText x={m.x + ux * 5.5} y={m.y + uy * 5.5 + 4} fontSize={12} fontWeight="bold" fill={color} textAnchor="middle">
        +
      </SvgText>
      <SvgText x={m.x - ux * 5.5} y={m.y - uy * 5.5 + 4} fontSize={12} fontWeight="bold" fill={color} textAnchor="middle">
        −
      </SvgText>
      {label && (
        <SvgText x={m.x - 20} y={m.y + 4} fontSize={13} fill={color} textAnchor="end">
          {label}
        </SvgText>
      )}
    </>
  );
}

/** Moving charge carriers along a closed path: `count` dots, evenly spaced, shifted by `phase`. */
export function Carriers({ path, count, phase, color }: { path: Pt[]; count: number; phase: number; color: string }) {
  const dots = [];
  for (let i = 0; i < count; i += 1) {
    const p = pointAt(path, i / count + phase);
    dots.push(<Circle key={i} cx={p.x} cy={p.y} r={3.4} fill={color} />);
  }
  return <>{dots}</>;
}

/** The readout under a stage. */
export function Readout({ children }: { children: ReactNode }) {
  const palette = usePalette();
  return <Text style={[styles.readout, { color: palette.text }]}>{children}</Text>;
}

export const styles = StyleSheet.create({
  stage: { borderRadius: 12, alignItems: 'center', paddingVertical: spacing.s, overflow: 'hidden' },
  readout: { fontSize: 15, fontVariant: ['tabular-nums'], textAlign: 'center', fontWeight: '600' },
  controls: { gap: spacing.s, marginTop: spacing.xs },
});
