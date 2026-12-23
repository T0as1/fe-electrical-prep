import { useEffect, useState } from 'react';
import { StyleSheet, View } from 'react-native';
import { Circle, Line, Text as SvgText } from 'react-native-svg';

import { spacing, usePalette } from '@/theme';
import { Slider } from '@/ui/Slider';
import { Readout, Stage, lerp, styles as shared, type Pt } from './shared';

/**
 * A junction you can play with: charges arrive from the left and leave
 * through two branches. Change what comes in, or what goes up, and the
 * third current has no choice: nothing can pile up at a point.
 */
const NODE: Pt = { x: 160, y: 110 };
const IN_FROM: Pt = { x: 20, y: 110 };
const UP_TO: Pt = { x: 160, y: 20 };
const RIGHT_TO: Pt = { x: 300, y: 110 };

function Stream({ from, to, current, phase, color }: { from: Pt; to: Pt; current: number; phase: number; color: string }) {
  // Dot density shows the current; every stream moves at the same speed.
  const count = Math.round(current * 1.6);
  const dots = [];
  for (let k = 0; k < count; k += 1) {
    const t = ((k / count + phase) % 1 + 1) % 1;
    const p = lerp(from, to, t);
    dots.push(<Circle key={k} cx={p.x} cy={p.y} r={3.4} fill={color} />);
  }
  return <>{dots}</>;
}

export function KclSim() {
  const palette = usePalette();
  const [iIn, setIn] = useState(6);
  const [iUp, setUp] = useState(2);
  const up = Math.min(iUp, iIn);
  const right = iIn - up;
  const [phase, setPhase] = useState(0);
  useEffect(() => {
    let handle = 0;
    let last: number | null = null;
    let alive = true;
    const step = (now: number) => {
      if (!alive) return;
      const dt = last === null ? 0 : Math.min(0.05, (now - last) / 1000);
      last = now;
      setPhase((ph) => (ph + 0.45 * dt) % 1);
      handle = requestAnimationFrame(step);
    };
    handle = requestAnimationFrame(step);
    return () => {
      alive = false;
      cancelAnimationFrame(handle);
    };
  }, []);
  const ink = palette.text;

  return (
    <View style={styles.wrap}>
      <Stage width={320} height={150}>
        <Line x1={IN_FROM.x} y1={IN_FROM.y} x2={NODE.x} y2={NODE.y} stroke={ink} strokeWidth={2} />
        <Line x1={NODE.x} y1={NODE.y} x2={UP_TO.x} y2={UP_TO.y} stroke={ink} strokeWidth={2} />
        <Line x1={NODE.x} y1={NODE.y} x2={RIGHT_TO.x} y2={RIGHT_TO.y} stroke={ink} strokeWidth={2} />
        <Circle cx={NODE.x} cy={NODE.y} r={4} fill={ink} />
        <Stream from={IN_FROM} to={NODE} current={iIn} phase={phase} color={palette.accent} />
        <Stream from={NODE} to={UP_TO} current={up} phase={phase} color={palette.correct} />
        <Stream from={NODE} to={RIGHT_TO} current={right} phase={phase} color={palette.warn} />
        <SvgText x={85} y={96} fontSize={13} fontWeight="bold" fill={palette.accent} textAnchor="middle">
          {`${iIn} A in`}
        </SvgText>
        <SvgText x={172} y={60} fontSize={13} fontWeight="bold" fill={palette.correct}>
          {`${up} A up`}
        </SvgText>
        <SvgText x={232} y={134} fontSize={13} fontWeight="bold" fill={palette.warn} textAnchor="middle">
          {`${right} A right`}
        </SvgText>
      </Stage>
      <Readout>
        in = out: {iIn} = {up} + {right}
      </Readout>
      <View style={shared.controls}>
        <Slider label="Current coming in" value={iIn} min={1} max={10} unit="A" onChange={setIn} />
        <Slider label="Current taking the upward branch" value={up} min={0} max={iIn} unit="A" onChange={setUp} color={palette.correct} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { gap: spacing.s },
});
