import { useEffect, useState } from 'react';
import { Animated, Easing, StyleSheet } from 'react-native';
import Svg, { Circle, Defs, Ellipse, G, Line, LinearGradient, Path, Polygon, Rect, Stop } from 'react-native-svg';

import type { Slot, Stage } from './rules';

/**
 * The robot, drawn from layered vector parts so that every upgrade stage and
 * every cosmetic is a few shapes rather than an image. The view box is
 * 120 × 150; the robot stands on the ground line at the bottom.
 */

export type Mood = 'idle' | 'happy' | 'sad';

export type RobotProps = {
  stage: Stage;
  cosmetics: Record<Slot, string>;
  size?: number;
  mood?: Mood;
  /** Idle bob and the antenna glow; off for lists and small badges. */
  animate?: boolean;
};

type Colors = { base: string; panel: string; dark: string };

const COLORS: Record<string, Colors> = {
  steel: { base: '#7B8BA5', panel: '#A3B1C7', dark: '#2B3442' },
  mint: { base: '#4FC3A1', panel: '#93DDC6', dark: '#1F4D40' },
  violet: { base: '#8B6CF6', panel: '#B9AAFA', dark: '#33255E' },
  gold: { base: '#E3B341', panel: '#F2D582', dark: '#5C4512' },
  crimson: { base: '#D9534F', panel: '#EC9290', dark: '#5A1F1D' },
  aurora: { base: 'url(#aurora)', panel: 'rgba(255,255,255,0.35)', dark: '#2A2440' },
};

const ACCENT = '#5EE1FF';
const LIGHT = '#FFD54F';
const FACE = '#1C232E';
const RED = '#D9463F';

export function Robot({ stage, cosmetics, size = 120, mood = 'idle', animate = true }: RobotProps) {
  const c = COLORS[cosmetics.color] ?? COLORS.steel;
  const bob = useState(() => new Animated.Value(0))[0];
  const pop = useState(() => new Animated.Value(1))[0];

  useEffect(() => {
    if (!animate) return;
    const loop = Animated.loop(
      Animated.sequence([
        Animated.timing(bob, { toValue: 1, duration: 1400, easing: Easing.inOut(Easing.quad), useNativeDriver: true }),
        Animated.timing(bob, { toValue: 0, duration: 1400, easing: Easing.inOut(Easing.quad), useNativeDriver: true }),
      ]),
    );
    loop.start();
    return () => loop.stop();
  }, [animate, bob]);

  useEffect(() => {
    if (mood === 'idle') return;
    pop.setValue(1);
    Animated.sequence([
      Animated.timing(pop, { toValue: mood === 'happy' ? 1.12 : 0.94, duration: 140, useNativeDriver: true }),
      Animated.spring(pop, { toValue: 1, friction: 4, useNativeDriver: true }),
    ]).start();
  }, [mood, pop]);

  const translateY = bob.interpolate({ inputRange: [0, 1], outputRange: [0, stage >= 4 ? -2 : -4] });
  const face = mood === 'idle' ? cosmetics.face : mood;
  const hovering = stage < 4;

  return (
    <Animated.View
      style={[styles.box, { width: size, height: size * 1.25, transform: [{ translateY }, { scale: pop }] }]}
    >
      <Svg width={size} height={size * 1.25} viewBox="0 0 120 150">
        <Defs>
          <LinearGradient id="aurora" x1="0" y1="0" x2="1" y2="1">
            <Stop offset="0" stopColor="#36D1C4" />
            <Stop offset="1" stopColor="#8B5CF6" />
          </LinearGradient>
        </Defs>

        {/* ground shadow */}
        <Ellipse cx="60" cy={hovering ? 134 : 143} rx={hovering ? 24 : 30} ry="4.5" fill="rgba(0,0,0,0.14)" />

        {/* accessories behind the body */}
        {cosmetics.accessory === 'cape' && (
          <Path
            d="M 36 80 L 84 80 L 97 130 Q 86 124 78 132 Q 69 124 60 132 Q 51 124 42 132 Q 34 124 23 130 Z"
            fill={RED}
          />
        )}

        {/* jet pack, stage 5: two nozzles under the body with the flames below them */}
        {stage >= 5 && (
          <G>
            <Rect x="24" y="112" width="12" height="16" rx="4" fill={c.dark} />
            <Rect x="84" y="112" width="12" height="16" rx="4" fill={c.dark} />
            <Ellipse cx="30" cy="134" rx="5.5" ry="9" fill="#FF8A3D" />
            <Ellipse cx="90" cy="134" rx="5.5" ry="9" fill="#FF8A3D" />
            <Ellipse cx="30" cy="131" rx="2.8" ry="5" fill={LIGHT} />
            <Ellipse cx="90" cy="131" rx="2.8" ry="5" fill={LIGHT} />
          </G>
        )}

        {/* legs, stage 4 */}
        {stage >= 4 && (
          <G>
            <Rect x="38" y="118" width="15" height="20" rx="5" fill={c.dark} />
            <Rect x="67" y="118" width="15" height="20" rx="5" fill={c.dark} />
            <Rect x="33" y="132" width="25" height="9" rx="4.5" fill={c.base} />
            <Rect x="62" y="132" width="25" height="9" rx="4.5" fill={c.base} />
          </G>
        )}

        {/* arms, stage 2 */}
        {stage >= 2 && (
          <G>
            <Rect x="10" y="82" width="13" height="32" rx="6.5" fill={c.base} />
            <Rect x="97" y="82" width="13" height="32" rx="6.5" fill={c.base} />
            <Circle cx="16.5" cy="117" r="6.5" fill={c.dark} />
            <Circle cx="103.5" cy="117" r="6.5" fill={c.dark} />
          </G>
        )}

        {/* neck and body */}
        <Rect x="52" y="64" width="16" height="14" rx="3" fill={c.dark} />
        <Rect x="26" y="76" width="68" height="48" rx="16" fill={c.base} />
        <Rect x="38" y="86" width="44" height="28" rx="9" fill={c.panel} />
        {stage >= 4 ? (
          <G>
            <Circle cx="60" cy="100" r="7" fill={ACCENT} opacity="0.9" />
            <Circle cx="58" cy="98" r="2.5" fill="#FFFFFF" opacity="0.9" />
          </G>
        ) : (
          <G>
            <Rect x="48" y="96" width="24" height="4" rx="2" fill={c.dark} opacity="0.35" />
            <Rect x="48" y="104" width="16" height="4" rx="2" fill={c.dark} opacity="0.35" />
          </G>
        )}
        {cosmetics.accessory === 'badge' && (
          <Polygon
            points="80,84 82.4,89.6 88.5,90 83.9,93.9 85.3,99.8 80,96.6 74.7,99.8 76.1,93.9 71.5,90 77.6,89.6"
            fill={LIGHT}
            stroke="#B98A00"
            strokeWidth="1"
          />
        )}
        {cosmetics.accessory === 'scarf' && (
          <G>
            <Rect x="38" y="66" width="44" height="13" rx="6.5" fill={RED} />
            <Rect x="70" y="72" width="11" height="24" rx="5" fill={RED} />
            <Rect x="70" y="88" width="11" height="3" rx="1.5" fill="#A8332D" />
          </G>
        )}

        {/* head */}
        <Rect x="28" y="18" width="64" height="52" rx="16" fill={c.base} />
        <Rect x="36" y="28" width="48" height="32" rx="10" fill={FACE} />
        <Face kind={face} />
        {/* ear bolts */}
        <Rect x="22" y="36" width="8" height="16" rx="3" fill={c.dark} />
        <Rect x="90" y="36" width="8" height="16" rx="3" fill={c.dark} />

        {/* antenna, stage 3 */}
        {stage >= 3 && (
          <G>
            <Line x1="60" y1="18" x2="60" y2="7" stroke={c.dark} strokeWidth="3" strokeLinecap="round" />
            <Circle cx="60" cy="6" r="5" fill={LIGHT} />
            {mood === 'happy' && <Circle cx="60" cy="6" r="9" fill={LIGHT} opacity="0.35" />}
          </G>
        )}

        <Hat kind={cosmetics.hat} />
        {cosmetics.accessory === 'halo' && (
          <Ellipse cx="60" cy="4" rx="20" ry="4.5" fill="none" stroke={LIGHT} strokeWidth="3" opacity="0.95" />
        )}
      </Svg>
    </Animated.View>
  );
}

function Face({ kind }: { kind: string }) {
  switch (kind) {
    case 'visor':
      return (
        <G>
          <Rect x="42" y="38" width="36" height="11" rx="5.5" fill={ACCENT} />
          <Rect x="46" y="40" width="10" height="3" rx="1.5" fill="#FFFFFF" opacity="0.8" />
        </G>
      );
    case 'happy':
      return (
        <G>
          <Path d="M 42 45 Q 49 36 56 45" stroke="#FFFFFF" strokeWidth="3" fill="none" strokeLinecap="round" />
          <Path d="M 64 45 Q 71 36 78 45" stroke="#FFFFFF" strokeWidth="3" fill="none" strokeLinecap="round" />
          <Path d="M 51 51 Q 60 58 69 51" stroke="#FFFFFF" strokeWidth="2.5" fill="none" strokeLinecap="round" />
        </G>
      );
    case 'sad':
      return (
        <G>
          <Circle cx="49" cy="42" r="6" fill="#FFFFFF" />
          <Circle cx="71" cy="42" r="6" fill="#FFFFFF" />
          <Circle cx="49" cy="44" r="3" fill={FACE} />
          <Circle cx="71" cy="44" r="3" fill={FACE} />
          <Path d="M 52 55 Q 60 50 68 55" stroke="#FFFFFF" strokeWidth="2.5" fill="none" strokeLinecap="round" />
        </G>
      );
    case 'shades':
      return (
        <G>
          <Rect x="40" y="36" width="17" height="12" rx="4" fill="#0B0F14" stroke="#4A5663" strokeWidth="1" />
          <Rect x="63" y="36" width="17" height="12" rx="4" fill="#0B0F14" stroke="#4A5663" strokeWidth="1" />
          <Line x1="57" y1="41" x2="63" y2="41" stroke="#4A5663" strokeWidth="2" />
          <Rect x="43" y="38" width="6" height="2" rx="1" fill="#FFFFFF" opacity="0.5" />
          <Path d="M 52 53 Q 60 57 68 53" stroke="#FFFFFF" strokeWidth="2.5" fill="none" strokeLinecap="round" />
        </G>
      );
    default:
      return (
        <G>
          <Circle cx="49" cy="42" r="6.5" fill="#FFFFFF" />
          <Circle cx="71" cy="42" r="6.5" fill="#FFFFFF" />
          <Circle cx="50.5" cy="43" r="3.2" fill={FACE} />
          <Circle cx="72.5" cy="43" r="3.2" fill={FACE} />
          <Circle cx="52" cy="41" r="1.2" fill="#FFFFFF" />
          <Circle cx="74" cy="41" r="1.2" fill="#FFFFFF" />
          <Path d="M 53 53 Q 60 57 67 53" stroke="#FFFFFF" strokeWidth="2.5" fill="none" strokeLinecap="round" />
        </G>
      );
  }
}

function Hat({ kind }: { kind: string }) {
  switch (kind) {
    case 'cap':
      return (
        <G>
          <Path d="M 34 24 Q 60 0 86 24 Z" fill={RED} />
          <Rect x="54" y="20" width="44" height="6" rx="3" fill="#A8332D" />
          <Circle cx="60" cy="8" r="2.5" fill="#A8332D" />
        </G>
      );
    case 'grad':
      return (
        <G>
          <Rect x="44" y="14" width="32" height="10" rx="2" fill="#15181D" />
          <Polygon points="60,2 98,16 60,30 22,16" fill="#1F242C" />
          <Line x1="60" y1="16" x2="86" y2="26" stroke={LIGHT} strokeWidth="2" />
          <Circle cx="87" cy="29" r="3" fill={LIGHT} />
        </G>
      );
    case 'hardhat':
      return (
        <G>
          <Path d="M 30 26 Q 60 -4 90 26 Z" fill="#F5C518" />
          <Ellipse cx="60" cy="26" rx="34" ry="4" fill="#D9A900" />
          <Rect x="56" y="6" width="8" height="18" rx="3" fill="#D9A900" opacity="0.6" />
        </G>
      );
    case 'crown':
      return (
        <G>
          <Polygon
            points="36,24 36,8 48,17 60,3 72,17 84,8 84,24"
            fill={LIGHT}
            stroke="#B98A00"
            strokeWidth="1.5"
            strokeLinejoin="round"
          />
          <Circle cx="48" cy="18" r="2" fill={RED} />
          <Circle cx="60" cy="14" r="2.2" fill={ACCENT} />
          <Circle cx="72" cy="18" r="2" fill={RED} />
        </G>
      );
    default:
      return null;
  }
}

const styles = StyleSheet.create({
  box: { alignItems: 'center', justifyContent: 'flex-end' },
});
