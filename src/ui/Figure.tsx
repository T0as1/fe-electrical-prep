import { useState } from 'react';
import {
  Modal,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
  useWindowDimensions,
  type LayoutChangeEvent,
} from 'react-native';
import { SvgXml } from 'react-native-svg';

import type { Figure as FigureData } from '@/data/types';
import { spacing, useColorSchemeName, usePalette } from '@/theme';

/** The ink colour the figures are drawn with; swapped for the light text colour in dark mode. */
const INK = '#1F2933';

/**
 * A question's diagram, scaled to the width it is given and recoloured for
 * dark mode. A tap opens it large: wide diagrams get small on a phone, and
 * the enlarged view scrolls sideways at a readable size.
 */
export function Figure({ figure }: { figure: FigureData }) {
  const palette = usePalette();
  const dark = useColorSchemeName() === 'dark';
  const [width, setWidth] = useState(0);
  const [open, setOpen] = useState(false);
  const onLayout = (e: LayoutChangeEvent) => setWidth(e.nativeEvent.layout.width);
  const shown = Math.min(width, figure.width * 1.15);
  const height = shown ? (shown * figure.height) / figure.width : 0;
  const xml = dark ? figure.svg.split(INK).join('#E6EAF0') : figure.svg;
  // Small on screen means the labels are hard to read; say so.
  const cramped = shown > 0 && shown / figure.width < 0.95;

  return (
    <>
      <Pressable
        onLayout={onLayout}
        accessibilityRole="imagebutton"
        accessibilityLabel={`${figure.alt.replace(/\.$/, '')}. Opens larger.`}
        onPress={() => setOpen(true)}
        style={({ pressed }) => [
          styles.box,
          { backgroundColor: palette.card, borderColor: palette.border, opacity: pressed ? 0.8 : 1 },
        ]}
      >
        {shown > 0 && <SvgXml xml={xml} width={shown} height={height} />}
        <Text style={[styles.hint, { color: palette.muted }]}>{cramped ? 'Tap to enlarge' : 'Figure'}</Text>
      </Pressable>
      {open && <Enlarged figure={figure} xml={xml} onClose={() => setOpen(false)} />}
    </>
  );
}

function Enlarged({ figure, xml, onClose }: { figure: FigureData; xml: string; onClose: () => void }) {
  const palette = usePalette();
  const { width: screenWidth, height: screenHeight } = useWindowDimensions();
  // At least the screen's width, and at least 1.6× the drawing's own size, so the labels are large.
  const bigWidth = Math.max(screenWidth - spacing.m * 2, figure.width * 1.6);
  const bigHeight = (bigWidth * figure.height) / figure.width;
  return (
    <Modal visible animationType="fade" transparent onRequestClose={onClose}>
      <View style={[styles.backdrop, { backgroundColor: palette.background }]}>
        <View style={styles.modalBar}>
          <Text style={[styles.alt, { color: palette.muted }]} numberOfLines={2}>
            {figure.alt}
          </Text>
          <Pressable
            accessibilityRole="button"
            onPress={onClose}
            hitSlop={10}
            style={({ pressed }) => [styles.close, { backgroundColor: palette.cardAlt, opacity: pressed ? 0.7 : 1 }]}
          >
            <Text style={[styles.closeText, { color: palette.text }]}>Close</Text>
          </Pressable>
        </View>
        <ScrollView
          horizontal
          maximumZoomScale={3}
          minimumZoomScale={1}
          contentContainerStyle={[styles.bigContent, { minHeight: screenHeight - 120 }]}
          showsHorizontalScrollIndicator
        >
          <Pressable onPress={onClose} accessibilityRole="button" accessibilityLabel="Close the enlarged figure">
            <SvgXml xml={xml} width={bigWidth} height={bigHeight} />
          </Pressable>
        </ScrollView>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  box: {
    alignItems: 'center',
    paddingTop: spacing.s,
    paddingBottom: spacing.xs,
    paddingHorizontal: spacing.xs,
    borderRadius: 12,
    borderWidth: StyleSheet.hairlineWidth,
    overflow: 'hidden',
    gap: 2,
  },
  hint: { fontSize: 11, fontWeight: '600', letterSpacing: 0.4, textTransform: 'uppercase' },
  backdrop: { flex: 1, padding: spacing.m, gap: spacing.m },
  modalBar: { flexDirection: 'row', alignItems: 'center', gap: spacing.m, paddingTop: spacing.l },
  alt: { flex: 1, fontSize: 13, lineHeight: 18 },
  close: { paddingHorizontal: 14, paddingVertical: 8, borderRadius: 10 },
  closeText: { fontWeight: '700' },
  bigContent: { alignItems: 'center', justifyContent: 'center', paddingVertical: spacing.m },
});
