import { useEffect, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import { Circle, Line, Rect, Text as SvgText } from 'react-native-svg';

import { play } from '@/learn/sound';
import { display, spacing, usePalette } from '@/theme';
import { Button } from '@/ui';
import { Battery, Readout, Resistor, Stage, pointAt, type Pt } from './shared';

/**
 * Walk a charge around a loop. The battery lifts it 12 V, each resistor
 * drops it, and when it gets back to where it started it is back at zero:
 * that is all Kirchhoff's voltage law says. The bar on the right is the
 * staircase: how high the charge is at each point.
 */
const V = 12;
const R1 = 2;
const R2 = 4;
const I = V / (R1 + R2);
const LOOP: Pt[] = [
  { x: 50, y: 150 },
  { x: 50, y: 40 },
  { x: 250, y: 40 },
  { x: 250, y: 150 },
];
/** Stops on the walk, as fractions of the loop, and what each leg does to the potential. */
const STOPS = [
  { t: 0, label: 'Start, at the − terminal', delta: 0 },
  { t: 0.177, label: `Through the battery: + ${V} V`, delta: V },
  { t: 0.5, label: `Through the ${R1} Ω: − ${I * R1} V`, delta: -I * R1 },
  { t: 0.677, label: `Through the ${R2} Ω: − ${I * R2} V`, delta: -I * R2 },
  { t: 1, label: 'Back at the start: 0 V', delta: 0 },
];

export function KvlSim() {
  const palette = usePalette();
  const [stop, setStop] = useState(0);
  const [t, setT] = useState(0);
  const target = STOPS[stop].t;

  // Glide the walker to the next stop.
  useEffect(() => {
    let handle = 0;
    let last: number | null = null;
    let alive = true;
    const step = (now: number) => {
      if (!alive) return;
      const dt = last === null ? 0 : Math.min(0.05, (now - last) / 1000);
      last = now;
      setT((cur) => {
        if (Math.abs(target - cur) < 0.002) return target;
        return cur + Math.sign(target - cur) * Math.min(Math.abs(target - cur), 0.6 * dt);
      });
      handle = requestAnimationFrame(step);
    };
    handle = requestAnimationFrame(step);
    return () => {
      alive = false;
      cancelAnimationFrame(handle);
    };
  }, [target]);

  const potential = STOPS.slice(0, stop + 1).reduce((sum, s) => sum + s.delta, 0);
  const walker = pointAt(LOOP, t === 1 ? 0.999 : t);
  const ink = palette.text;
  const barH = 110;
  const barY = 40;
  const h = (potential / V) * barH;
  const done = stop === STOPS.length - 1;

  const next = () => {
    if (done) {
      setStop(0);
      setT(0);
      return;
    }
    play('tick');
    setStop(stop + 1);
  };

  return (
    <View style={styles.wrap}>
      <Stage width={340} height={190}>
        <Battery a={LOOP[0]} b={LOOP[1]} color={ink} label={`${V} V`} />
        <Resistor a={LOOP[1]} b={LOOP[2]} color={ink} />
        <SvgText x={150} y={28} fontSize={13} fill={ink} textAnchor="middle">
          {`${R1} Ω`}
        </SvgText>
        <Resistor a={LOOP[2]} b={LOOP[3]} color={ink} />
        <SvgText x={262} y={99} fontSize={13} fill={ink}>
          {`${R2} Ω`}
        </SvgText>
        <Line x1={LOOP[3].x} y1={LOOP[3].y} x2={LOOP[0].x} y2={LOOP[0].y} stroke={ink} strokeWidth={2} />
        <Circle cx={walker.x} cy={walker.y} r={7} fill={palette.accent} stroke={palette.card} strokeWidth={2} />
        {/* the staircase: how high the charge is */}
        <Rect x={305} y={barY} width={14} height={barH} rx={3} fill="none" stroke={palette.border} strokeWidth={1.5} />
        <Rect x={305} y={barY + barH - h} width={14} height={h} rx={3} fill={palette.accent} />
        <SvgText x={312} y={barY + barH + 18} fontSize={11} fill={palette.muted} textAnchor="middle">
          {`${potential} V`}
        </SvgText>
        <SvgText x={312} y={barY - 8} fontSize={10} fill={palette.muted} textAnchor="middle">
          height
        </SvgText>
      </Stage>
      <Readout>{STOPS[stop].label}</Readout>
      <View style={styles.tally}>
        {STOPS.slice(1, stop + 1).map((s, k) => (
          <Text key={k} style={[styles.tallyLine, { color: s.delta > 0 ? palette.correct : s.delta < 0 ? palette.wrong : palette.text }]}>
            {s.delta > 0 ? `+${s.delta}` : s.delta < 0 ? `${s.delta}` : '= 0'}
          </Text>
        ))}
      </View>
      <Button title={done ? 'Walk it again' : stop === 0 ? 'Take the first step' : 'Take the next step'} kind="secondary" onPress={next} />
      {done && (
        <Text style={[styles.conclusion, { color: palette.text }]}>
          {`+${V} − ${I * R1} − ${I * R2} = 0. Every loop, every time: the rises equal the drops.`}
        </Text>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { gap: spacing.s },
  tally: { flexDirection: 'row', gap: spacing.m, justifyContent: 'center', minHeight: 22 },
  tallyLine: { ...display('700'), fontSize: 17 },
  conclusion: { fontSize: 15, lineHeight: 22, textAlign: 'center' },
});
