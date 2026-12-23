import { Link, Stack, useLocalSearchParams } from 'expo-router';
import { FlatList, Pressable, StyleSheet, Text, View } from 'react-native';

import { AREA_BY_ID, type AreaId } from '@/data/areas';
import { questionsInArea } from '@/data/bank';
import { spacing, usePalette } from '@/theme';

export default function AreaScreen() {
  const palette = usePalette();
  const { id } = useLocalSearchParams<{ id: string }>();
  const area = AREA_BY_ID[id as AreaId];

  if (!area) {
    return (
      <View style={styles.center}>
        <Text style={{ color: palette.muted }}>Unknown area.</Text>
      </View>
    );
  }

  const questions = questionsInArea(area.id);

  return (
    <>
      <Stack.Screen options={{ title: area.name }} />
      <FlatList
        data={questions}
        keyExtractor={(q) => q.id}
        contentContainerStyle={styles.list}
        ListHeaderComponent={
          <Text style={[styles.subtitle, { color: palette.muted }]}>
            {questions.length} question{questions.length === 1 ? '' : 's'} · tap one to practise
          </Text>
        }
        renderItem={({ item, index }) => (
          <Link href={{ pathname: '/question/[id]', params: { id: item.id } }} asChild>
            <Pressable
              style={({ pressed }) => [
                styles.row,
                { backgroundColor: palette.card, borderColor: palette.border, opacity: pressed ? 0.7 : 1 },
              ]}
            >
              <Text style={[styles.rowTitle, { color: palette.text }]}>
                {index + 1}. {item.topic}
              </Text>
              <Text style={[styles.rowMeta, { color: palette.muted }]} numberOfLines={2}>
                {item.stem}
              </Text>
            </Pressable>
          </Link>
        )}
      />
    </>
  );
}

const styles = StyleSheet.create({
  center: { flex: 1, alignItems: 'center', justifyContent: 'center' },
  list: { padding: spacing.m, gap: spacing.s },
  subtitle: { fontSize: 14, marginBottom: spacing.s },
  row: {
    padding: spacing.m,
    borderRadius: 12,
    borderWidth: StyleSheet.hairlineWidth,
    gap: spacing.xs,
  },
  rowTitle: { fontSize: 16, fontWeight: '600', textTransform: 'capitalize' },
  rowMeta: { fontSize: 13 },
});
