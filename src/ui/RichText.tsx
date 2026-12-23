import { Platform, StyleSheet, Text, type StyleProp, type TextProps, type TextStyle } from 'react-native';

/**
 * Text with the bank's light maths notation rendered as real sub- and
 * superscripts: `V_DS`, `R_{eq}`, `x^2`, `e^(−t/τ)`, `∫₀^π`. The rule mirrors
 * tools/bank/fig.py so a symbol reads the same in a stem and in its figure.
 *
 * `_` takes the longest following run of letters and digits (Greek included),
 * or a {braced} group. `^` takes a {braced} group, a (parenthesised) group
 * (shown without the parentheses), or a signed number or word.
 */
export type Piece = { text: string; kind: 'plain' | 'sub' | 'sup' };

const SUB_RUN = /^[A-Za-z0-9\u03B1-\u03C9\u0391-\u03A9]+/;
const SUP_RUN = /^[+\u2212\u00B1-]?[A-Za-z0-9\u03C0\u221E]+(?:\.[0-9]+)?/;

export function parseRich(input: string): Piece[] {
  const pieces: Piece[] = [];
  let plain = '';
  const flush = () => {
    if (plain) pieces.push({ text: plain, kind: 'plain' });
    plain = '';
  };
  let i = 0;
  while (i < input.length) {
    const ch = input[i];
    if (ch !== '_' && ch !== '^') {
      plain += ch;
      i += 1;
      continue;
    }
    const kind = ch === '_' ? 'sub' : 'sup';
    const rest = input.slice(i + 1);
    let group: string | null = null;
    let consumed = 0;
    if (rest.startsWith('{')) {
      const close = rest.indexOf('}');
      if (close > 0) {
        group = rest.slice(1, close);
        consumed = close + 1;
      }
    } else if (kind === 'sup' && rest.startsWith('(')) {
      const close = matchingParen(rest);
      if (close > 0) {
        group = rest.slice(1, close);
        consumed = close + 1;
      }
    } else {
      const m = rest.match(kind === 'sub' ? SUB_RUN : SUP_RUN);
      if (m) {
        group = m[0];
        consumed = m[0].length;
      }
    }
    if (group === null) {
      plain += ch;
      i += 1;
      continue;
    }
    flush();
    pieces.push({ text: group, kind });
    i += 1 + consumed;
  }
  flush();
  return pieces;
}

/** Index of the parenthesis that closes the one at position 0, or -1. */
function matchingParen(s: string): number {
  let depth = 0;
  for (let j = 0; j < s.length; j += 1) {
    if (s[j] === '(') depth += 1;
    else if (s[j] === ')') {
      depth -= 1;
      if (depth === 0) return j;
    }
  }
  return -1;
}

/** True when the text has any notation worth parsing; plain text is rendered as is. */
export function hasNotation(text: string): boolean {
  return text.includes('_') || text.includes('^');
}

export function RichText({
  children,
  style,
  ...rest
}: Omit<TextProps, 'children' | 'style'> & { children: string; style?: StyleProp<TextStyle> }) {
  if (!hasNotation(children)) {
    return (
      <Text style={style} {...rest}>
        {children}
      </Text>
    );
  }
  const flat = StyleSheet.flatten(style) ?? {};
  const size = typeof flat.fontSize === 'number' ? flat.fontSize : 15;
  const small = Math.round(size * 0.72);
  return (
    <Text style={style} {...rest}>
      {parseRich(children).map((piece, index) =>
        piece.kind === 'plain' ? (
          piece.text
        ) : (
          <Text
            key={index}
            style={[
              { fontSize: small },
              Platform.OS === 'web' && {
                position: 'relative',
                top: piece.kind === 'sub' ? Math.round(size * 0.18) : -Math.round(size * 0.35),
              },
            ]}
          >
            {piece.text}
          </Text>
        ),
      )}
    </Text>
  );
}
