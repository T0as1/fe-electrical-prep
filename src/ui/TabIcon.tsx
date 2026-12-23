import Svg, { Circle, Line, Path, Rect } from 'react-native-svg';

export type TabIconName = 'today' | 'learn' | 'exam' | 'robot';

/**
 * The four tab icons, drawn as simple strokes so they match the figures and
 * the robot and need no icon font (which the web build would have to load).
 */
export function TabIcon({ name, color, size = 24, focused = false }: { name: TabIconName; color: string; size?: number; focused?: boolean }) {
  const sw = focused ? 2.4 : 2;
  const common = { stroke: color, strokeWidth: sw, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const, fill: 'none' };
  switch (name) {
    case 'today':
      return (
        <Svg width={size} height={size} viewBox="0 0 24 24">
          <Rect x={3} y={5} width={18} height={16} rx={3} {...common} />
          <Line x1={3} y1={10} x2={21} y2={10} {...common} />
          <Line x1={8} y1={3} x2={8} y2={7} {...common} />
          <Line x1={16} y1={3} x2={16} y2={7} {...common} />
          <Path d="M8.5 15.5 11 18l4.5-5" {...common} />
        </Svg>
      );
    case 'learn':
      return (
        <Svg width={size} height={size} viewBox="0 0 24 24">
          <Path d="M12 6.5c-1.6-1.5-4.2-2-8-1.8v13.6c3.8-.2 6.4.3 8 1.7 1.6-1.4 4.2-1.9 8-1.7V4.7c-3.8-.2-6.4.3-8 1.8Z" {...common} />
          <Line x1={12} y1={6.5} x2={12} y2={20} {...common} />
        </Svg>
      );
    case 'exam':
      return (
        <Svg width={size} height={size} viewBox="0 0 24 24">
          <Circle cx={12} cy={13.5} r={7.5} {...common} />
          <Line x1={12} y1={9.5} x2={12} y2={13.5} {...common} />
          <Line x1={12} y1={13.5} x2={15} y2={15.5} {...common} />
          <Line x1={9.5} y1={2.5} x2={14.5} y2={2.5} {...common} />
          <Line x1={12} y1={2.5} x2={12} y2={6} {...common} />
        </Svg>
      );
    case 'robot':
      return (
        <Svg width={size} height={size} viewBox="0 0 24 24">
          <Rect x={4} y={8} width={16} height={12} rx={3.5} {...common} />
          <Line x1={12} y1={8} x2={12} y2={4.5} {...common} />
          <Circle cx={12} cy={3.5} r={1.2} fill={color} stroke="none" />
          <Circle cx={9} cy={14} r={1.4} fill={color} stroke="none" />
          <Circle cx={15} cy={14} r={1.4} fill={color} stroke="none" />
          <Line x1={1.5} y1={12} x2={4} y2={12} {...common} />
          <Line x1={20} y1={12} x2={22.5} y2={12} {...common} />
        </Svg>
      );
  }
}
