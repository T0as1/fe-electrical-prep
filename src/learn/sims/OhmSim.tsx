import { useEffect, useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { Circle, Line, Path, Text as SvgText } from 'react-native-svg';

import { hum, useSoundOn } from '@/learn/sound';
import { spacing, usePalette } from '@/theme';
import { Slider } from '@/ui/Slider';
import { Battery, Carriers, Readout, Resistor, Stage, styles as shared, type Pt } from './shared';

/**
 * Ohm's law you can feel: a battery, a resistor and a lamp in one loop.
 * Drag the voltage and the charges speed up and the lamp brightens; drag
 * the resistance and they slow down. The current is the loop's one number,
 * I = V/R, and (optionally) a hum whose pitch follows it.
 */
const LOOP: Pt[] = [
  { x: 50, y: 150 },
  { x: 50, y: 40 },
  { x: 290, y: 40 },
  { x: 290, y: 150 },
];

export function OhmSim() {
  const palette = usePalette();
  const soundOn = useSoundOn();
  const [v, setV] = useState(9);
  const [r, setR] = useState(3);
  const [hear, setHear] = useState(false);
  const i = v / r;
  const p = v * i;
  // Charges move at a speed set by the current, capped so they stay visible.
  const [phase, setPhase] = useState(0);
  useEffect(() => {
    let handle = 0;
    let last: number | null = null;
    let alive = true;
    const speed = Math.min(3, 0.22 * i);
    const step = (now: number) => {
      if (!alive) return;
      const dt = last === null ? 0 : Math.min(0.05, (now - last) / 1000);
      last = now;
      setPhase((ph) => (ph + speed * dt) % 1);
      handle = requestAnimationFrame(step);
    };
    handle = requestAnimationFrame(step);
    return () => {
      alive = false;
      cancelAnimationFrame(handle);
    };
  }, [i]);

  // The hum follows the current while it is switched on, and stops with the sim.
  useEffect(() => {
    if (hear && soundOn) hum.set(i);
    else hum.stop();
  }, [hear, soundOn, i]);
  useEffect(() => () => hum.stop(), []);

  const glow = Math.min(1, Math.log1p(p) / Math.log1p(120));
  const lamp = { x: 170, y: 40 };
  const ink = palette.text;

  return (
    <View style={styles.wrap}>
      <Stage width={340} height={190}>
        {/* wires */}
        <Line x1={50} y1={150} x2={290} y2={150} stroke={ink} strokeWidth={2} />
        <Line x1={50} y1={40} x2={lamp.x - 16} y2={40} stroke={ink} strokeWidth={2} />
        <Line x1={lamp.x + 16} y1={40} x2={290} y2={40} stroke={ink} strokeWidth={2} />
        <Battery a={{ x: 50, y: 150 }} b={{ x: 50, y: 40 }} color={ink} label={`${v} V`} />
        <Resistor a={{ x: 290, y: 40 }} b={{ x: 290, y: 150 }} color={ink} />
        <SvgText x={305} y={99} fontSize={13} fill={ink}>
          {`${r} Ω`}
        </SvgText>
        {/* lamp: halo, bulb, filament */}
        <Circle cx={lamp.x} cy={lamp.y} r={26} fill="#FFC53D" opacity={0.45 * glow} />
        <Circle cx={lamp.x} cy={lamp.y} r={16} fill="#FFD66B" opacity={0.25 + 0.75 * glow} stroke={ink} strokeWidth={2} />
        <Path d={`M ${lamp.x - 7} ${lamp.y + 3} q 3.5 -9 7 0 q 3.5 9 7 0`} stroke={glow > 0.15 ? '#B45309' : ink} strokeWidth={1.8} fill="none" />
        <Carriers path={LOOP} count={16} phase={phase} color={palette.accent} />
        <SvgText x={170} y={178} fontSize={13} fill={palette.muted} textAnchor="middle">
          {`${i.toFixed(i >= 10 ? 0 : 1)} A flowing · ${p >= 100 ? p.toFixed(0) : p.toFixed(1)} W in the lamp`}
        </SvgText>
      </Stage>
      <Readout>
        I = V/R = {v}/{r} = {i.toFixed(2)} A
      </Readout>
      <View style={shared.controls}>
        <Slider label="Voltage (the push)" value={v} min={1} max={24} unit="V" onChange={setV} />
        <Slider label="Resistance (the opposition)" value={r} min={1} max={24} unit="Ω" onChange={setR} color={palette.warn} />
      </View>
      <Pressable
        accessibilityRole="switch"
        accessibilityState={{ checked: hear }}
        onPress={() => setHear((h) => !h)}
        style={({ pressed }) => [styles.hear, { opacity: pressed ? 0.6 : 1 }]}
      >
        <Text style={[styles.hearText, { color: hear ? palette.accent : palette.muted }]}>
          {hear ? '🔊 Hum on: higher pitch, more current' : soundOn ? '🔈 Hear the current' : '🔇 Sounds are off in Settings'}
        </Text>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { gap: spacing.s },
  hear: { alignSelf: 'flex-start', paddingVertical: 2 },
  hearText: { fontSize: 13, fontWeight: '600' },
});
