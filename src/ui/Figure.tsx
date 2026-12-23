import { useState } from 'react';
import { StyleSheet, View, type LayoutChangeEvent } from 'react-native';
import { SvgXml } from 'react-native-svg';

import type { Figure as FigureData } from '@/data/types';
import { spacing, useColorSchemeName, usePalette } from '@/theme';

/** The ink colour the figures are drawn with; swapped for the light text colour in dark mode. */
const INK = '#1F2933';

/** A question's diagram, scaled to the width it is given and recoloured for dark mode. */
export function Figure({ figure }: { figure: FigureData }) {
  const palette = usePalette();
  const dark = useColorSchemeName() === 'dark';
  const [width, setWidth] = useState(0);
  const onLayout = (e: LayoutChangeEvent) => setWidth(e.nativeEvent.layout.width);
  const shown = Math.min(width, figure.width * 1.15);
  const height = shown ? (shown * figure.height) / figure.width : 0;
  const xml = dark ? figure.svg.split(INK).join('#E6EAF0') : figure.svg;

  return (
    <View
      onLayout={onLayout}
      accessibilityRole="image"
      accessibilityLabel={figure.alt}
      style={[styles.box, { backgroundColor: palette.card, borderColor: palette.border }]}
    >
      {shown > 0 && <SvgXml xml={xml} width={shown} height={height} />}
    </View>
  );
}

const styles = StyleSheet.create({
  box: {
    alignItems: 'center',
    paddingVertical: spacing.s,
    paddingHorizontal: spacing.xs,
    borderRadius: 12,
    borderWidth: StyleSheet.hairlineWidth,
    overflow: 'hidden',
  },
});
