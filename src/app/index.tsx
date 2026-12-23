import { Link } from 'expo-router';
import { FlatList, Pressable, StyleSheet, Text, View } from 'react-native';

import { LAUNCH_TOTAL } from '@/data/areas';
import { BANK_VERSION, QUESTIONS, countsByArea, type AreaCount } from '@/data/bank';
import { spacing, usePalette } from '@/theme';

export default function HomeScreen() {
  const palette = usePalette();
  const counts = countsByArea();

  return (
    <FlatList
      data={counts}
      keyExtractor={(item) => item.area.id}
      contentContainerStyle={styles.list}
      ListHeaderComponent={
        <View style={styles.header}>
          <Text style={[styles.title, { color: palette.text }]}>Practice by area</Text>
          <Text style={[styles.subtitle, { color: palette.muted }]}>
            {QUESTIONS.length} of {LAUNCH_TOTAL} launch questions in the bank · bank v{BANK_VERSION}
          </Text>
        </View>
      }
      renderItem={({ item }) => <AreaRow item={item} />}
    />
  );
}

function AreaRow({ item }: { item: AreaCount }) {
  const palette = usePalette();
  const { area, count } = item;
  const empty = count === 0;

  return (
    <Link href={{ pathname: '/area/[id]', params: { id: area.id } }} asChild disabled={empty}>
      <Pressable
        style={({ pressed }) => [
          styles.row,
          { backgroundColor: palette.card, borderColor: palette.border, opacity: pressed ? 0.7 : 1 },
        ]}
      >
        <View style={styles.rowText}>
          <Text style={[styles.rowTitle, { color: empty ? palette.muted : palette.text }]}>
            {area.number}. {area.name}
          </Text>
          <Text style={[styles.rowMeta, { color: palette.muted }]}>
            {area.range[0]} to {area.range[1]} exam questions · {count} of {area.launch} written
          </Text>
        </View>
        <Text style={[styles.chevron, { color: palette.muted }]}>{empty ? '' : '›'}</Text>
      </Pressable>
    </Link>
  );
}

const styles = StyleSheet.create({
  list: { padding: spacing.m, gap: spacing.s },
  header: { marginBottom: spacing.s },
  title: { fontSize: 24, fontWeight: '700' },
  subtitle: { fontSize: 14, marginTop: spacing.xs },
  row: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: spacing.m,
    borderRadius: 12,
    borderWidth: StyleSheet.hairlineWidth,
  },
  rowText: { flex: 1, gap: spacing.xs },
  rowTitle: { fontSize: 16, fontWeight: '600' },
  rowMeta: { fontSize: 13 },
  chevron: { fontSize: 22, marginLeft: spacing.s },
});
