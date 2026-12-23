#!/usr/bin/env node
/**
 * Checks src/data/bank/questions.json against the rules in src/data/types.ts
 * and prints how far each area is from its launch target.
 *
 *   npm run validate
 *
 * Exits with code 1 if any question breaks a rule, so it can gate a commit
 * or a build.
 */
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const areas = JSON.parse(readFileSync(join(root, 'src/data/areas.json'), 'utf8'));
const bank = JSON.parse(readFileSync(join(root, 'src/data/bank/questions.json'), 'utf8'));
const chapters = JSON.parse(readFileSync(join(root, 'src/data/chapters.json'), 'utf8'));

const areaById = new Map(areas.map((a) => [a.id, a]));
const errors = [];
const fail = (q, message) => errors.push(`${q?.id ?? '(no id)'}: ${message}`);

if (!Number.isInteger(bank.version) || bank.version < 1) {
  errors.push('bank.version must be a positive integer');
}
if (!Array.isArray(bank.questions)) {
  errors.push('bank.questions must be an array');
  for (const [key, chapterId] of chapterOfTopic) {
  if (!topicsUsed.has(key)) errors.push(`chapter ${key.split(':')[0]}/${chapterId}: topic "${key.split(':')[1]}" has no question`);
}

// Courses: every lesson belongs to a chapter of its area and every step is well-formed.
const coursesDir = join(root, 'src/data/courses');
if (existsSync(coursesDir)) {
  for (const file of readdirSync(coursesDir).filter((f) => f.endsWith('.json'))) {
    const course = JSON.parse(readFileSync(join(coursesDir, file), 'utf8'));
    const where = `courses/${file}`;
    if (!areaById.has(course.area)) errors.push(`${where}: unknown area "${course.area}"`);
    const chapterIds = new Set((chapters[course.area] ?? []).map((c) => c.id));
    for (const [chapterId, lesson] of Object.entries(course.lessons ?? {})) {
      const at = `${where} ${chapterId}`;
      if (!chapterIds.has(chapterId)) errors.push(`${at}: no such chapter in src/data/chapters.json`);
      if (lesson.area !== course.area || lesson.chapter !== chapterId) errors.push(`${at}: lesson area/chapter do not match its key`);
      if (typeof lesson.goal !== 'string' || lesson.goal.length < 10) errors.push(`${at}: needs a goal line`);
      if (!Number.isInteger(lesson.minutes) || lesson.minutes < 1) errors.push(`${at}: minutes must be a positive integer`);
      if (!Array.isArray(lesson.steps) || lesson.steps.length < 3) errors.push(`${at}: a lesson needs at least three steps`);
      let checks = 0;
      for (const [i, step] of (lesson.steps ?? []).entries()) {
        const sat = `${at} step ${i + 1}`;
        switch (step.kind) {
          case 'idea':
            if (typeof step.text !== 'string' || step.text.length < 20) errors.push(`${sat}: idea needs text`);
            break;
          case 'example':
            if (typeof step.problem !== 'string' || !Array.isArray(step.lines) || step.lines.length === 0 || typeof step.answer !== 'string')
              errors.push(`${sat}: example needs a problem, lines and an answer`);
            break;
          case 'check':
            checks += 1;
            if (!Array.isArray(step.options) || step.options.length < 2 || step.options.length > 4) errors.push(`${sat}: check needs 2 to 4 options`);
            else if (new Set(step.options).size !== step.options.length) errors.push(`${sat}: check has duplicate options`);
            if (!Number.isInteger(step.answer) || step.answer < 0 || step.answer >= (step.options?.length ?? 0)) errors.push(`${sat}: check answer out of range`);
            if (typeof step.explanation !== 'string' || step.explanation.length < 10) errors.push(`${sat}: check needs an explanation`);
            break;
          case 'recap':
            if (!Array.isArray(step.items) || step.items.length === 0) errors.push(`${sat}: recap needs items`);
            break;
          case 'story':
            if (typeof step.title !== 'string' || typeof step.text !== 'string' || step.text.length < 40) errors.push(`${sat}: story needs a title and text`);
            break;
          case 'sim':
            if (!['ohm', 'kcl', 'kvl'].includes(step.sim)) errors.push(`${sat}: unknown playground "${step.sim}"`);
            if (typeof step.title !== 'string' || typeof step.text !== 'string') errors.push(`${sat}: sim needs a title and text`);
            break;
          default:
            errors.push(`${sat}: unknown step kind "${step.kind}"`);
        }
        if (step.figure && (typeof step.figure.svg !== 'string' || typeof step.figure.alt !== 'string' || !step.figure.alt))
          errors.push(`${sat}: figure needs svg and alt`);
        for (const text of [step.text, step.problem, step.explanation, step.prompt, ...(step.lines ?? []), ...(step.items ?? [])]) {
          if (typeof text === 'string' && /[^ ]  [^ ]|--| [,.;:]/.test(text)) errors.push(`${sat}: typography (double space, -- or space before punctuation)`);
        }
      }
      if (checks === 0) errors.push(`${at}: a lesson needs at least one check`);
      if (lesson.steps?.[lesson.steps.length - 1]?.kind !== 'recap') errors.push(`${at}: the last step should be a recap`);
    }
  }
}

report();
}

for (const a of areas) {
  if (!Number.isInteger(a.free) || a.free < 1) errors.push(`area ${a.id}: free must be a positive integer`);
}

// Chapters: every area has an ordered list, every topic sits in exactly one chapter.
const chapterOfTopic = new Map();
const sections = new Set(['foundations', 'circuits', 'power', 'computing']);
for (const a of areas) {
  if (!sections.has(a.section)) errors.push(`area ${a.id}: section must be one of ${[...sections].join(', ')}`);
  const list = chapters[a.id];
  if (!Array.isArray(list) || list.length === 0) {
    errors.push(`area ${a.id}: no chapters in src/data/chapters.json`);
    continue;
  }
  const ids = new Set();
  for (const c of list) {
    if (typeof c.id !== 'string' || !/^[a-z0-9-]+$/.test(c.id)) errors.push(`area ${a.id}: chapter id "${c.id}" must be a slug`);
    if (ids.has(c.id)) errors.push(`area ${a.id}: chapter id "${c.id}" is used twice`);
    ids.add(c.id);
    if (typeof c.title !== 'string' || c.title.length < 3) errors.push(`area ${a.id}: chapter ${c.id} needs a title`);
    if (!Array.isArray(c.topics) || c.topics.length === 0) errors.push(`area ${a.id}: chapter ${c.id} lists no topics`);
    for (const t of c.topics ?? []) {
      const key = `${a.id}:${t}`;
      if (chapterOfTopic.has(key)) errors.push(`area ${a.id}: topic "${t}" is in two chapters`);
      chapterOfTopic.set(key, c.id);
    }
  }
}
const topicsUsed = new Set();

const seen = new Set();
const textFields = ['topic', 'stem', 'explanation', 'handbook'];

for (const q of bank.questions) {
  if (typeof q.id !== 'string' || !/^[a-z]+-\d{3}$/.test(q.id)) {
    fail(q, 'id must look like area-001');
  } else {
    if (seen.has(q.id)) fail(q, 'duplicate id');
    seen.add(q.id);
    if (q.id.split('-')[0] !== q.area) fail(q, `id prefix must match area "${q.area}"`);
  }

  if (!areaById.has(q.area)) fail(q, `unknown area "${q.area}"`);
  else if (typeof q.topic === 'string') {
    if (!chapterOfTopic.has(`${q.area}:${q.topic}`)) fail(q, `topic "${q.topic}" is not in any chapter of ${q.area} (src/data/chapters.json)`);
    topicsUsed.add(`${q.area}:${q.topic}`);
  }

  for (const field of textFields) {
    if (typeof q[field] !== 'string' || q[field].trim().length === 0) {
      fail(q, `${field} must be a non-empty string`);
    }
  }
  if (typeof q.explanation === 'string' && q.explanation.trim().length < 40) {
    fail(q, 'explanation is too short to be a worked solution');
  }

  if (!Array.isArray(q.options) || q.options.length !== 4) {
    fail(q, 'options must have exactly four entries');
  } else {
    if (q.options.some((o) => typeof o !== 'string' || o.trim().length === 0)) {
      fail(q, 'every option must be a non-empty string');
    }
    if (new Set(q.options.map((o) => String(o).trim())).size !== 4) {
      fail(q, 'options must be distinct');
    }
  }

  if (q.figure !== undefined) {
    const f = q.figure;
    if (!f || typeof f.svg !== 'string' || !f.svg.startsWith('<svg') || !f.svg.endsWith('</svg>')) {
      fail(q, 'figure.svg must be an <svg>…</svg> string');
    } else if (!tagsBalance(f.svg)) {
      fail(q, 'figure.svg has unbalanced tags');
    }
    if (typeof f.width !== 'number' || typeof f.height !== 'number') fail(q, 'figure needs width and height');
    if (typeof f.alt !== 'string' || f.alt.trim().length < 10) fail(q, 'figure.alt must describe the figure');
  }

  if (![0, 1, 2, 3].includes(q.answer)) fail(q, 'answer must be 0, 1, 2 or 3');
  if (![1, 2, 3].includes(q.difficulty)) fail(q, 'difficulty must be 1, 2 or 3');

  if (!['draft', 'approved'].includes(q.status)) {
    fail(q, 'status must be draft or approved');
  } else if (q.status === 'approved' && (!q.reviewedBy || !q.reviewedOn)) {
    fail(q, 'approved questions need reviewedBy and reviewedOn');
  }

  // The app name, keywords and content never use the exam board's name.
  const allText = [...textFields.map((f) => q[f]), ...(Array.isArray(q.options) ? q.options : [])]
    .filter((t) => typeof t === 'string')
    .join(' ');
  if (/ncees/i.test(allText)) fail(q, 'question text must not mention NCEES');

  // Typography slips that a reader notices: ASCII hyphens as minus signs in
  // options, doubled spaces, a space before punctuation, straight quotes mixed
  // with curly ones, and a stray '--'.
  for (const field of ['stem', 'explanation']) {
    const t = q[field];
    if (typeof t !== 'string') continue;
    if (/ {2,}/.test(t) && !t.includes('\n')) fail(q, `${field} has a double space`);
    if (/ [,.;:]( |$)/.test(t)) fail(q, `${field} has a space before punctuation`);
    if (/--/.test(t)) fail(q, `${field} has a double hyphen`);
    if (/\.\./.test(t) && !/\.\.\./.test(t)) fail(q, `${field} has a doubled period`);
  }
  if (Array.isArray(q.options)) {
    for (const o of q.options) {
      if (/^-\d/.test(o)) fail(q, `option "${o}" uses a hyphen for a minus sign (use −)`);
      if (/ {2,}/.test(o) || /\s$/.test(o) || /^\s/.test(o)) fail(q, `option "${o}" has stray spaces`);
    }
    // A numeric correct answer should be quoted in the worked explanation
    // (small counts may be spelled out: "four flip-flops").
    const correct = q.options[q.answer];
    const num = typeof correct === 'string' ? correct.match(/^([−-]?[\d.,]+)(?:\s[^\s,]+)*$/) : null;
    if (num && typeof q.explanation === 'string') {
      const plain = num[1].replace(/,/g, '');
      const hay = q.explanation.replace(/,/g, '');
      const words = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'];
      const spelled = /^\d{1,2}$/.test(plain) && Number(plain) <= 12 ? new RegExp(`\\b${words[Number(plain)]}\\b`, 'i') : null;
      if (!hay.includes(plain) && !(spelled && spelled.test(hay))) {
        fail(q, `explanation never states the correct answer ${num[1]}`);
      }
    }
  }
}

report();

/** A cheap well-formedness check: every opening tag is closed in order. */
function tagsBalance(svg) {
  const stack = [];
  const re = /<\/?([a-zA-Z][\w:-]*)[^>]*?(\/?)>/g;
  let m;
  while ((m = re.exec(svg))) {
    const [whole, name, selfClosing] = m;
    if (whole.startsWith('</')) {
      if (stack.pop() !== name) return false;
    } else if (!selfClosing) {
      stack.push(name);
    }
  }
  return stack.length === 0;
}

function report() {
  const counts = new Map(areas.map((a) => [a.id, { total: 0, approved: 0 }]));
  for (const q of bank.questions ?? []) {
    const c = counts.get(q.area);
    if (!c) continue;
    c.total += 1;
    if (q.status === 'approved') c.approved += 1;
  }

  console.log(`Bank v${bank.version}: ${bank.questions?.length ?? 0} questions\n`);
  console.log('area                                          written  approved  launch');
  let launch = 0;
  for (const a of areas) {
    const c = counts.get(a.id);
    launch += a.launch;
    console.log(
      `${String(a.number).padStart(2)}. ${a.name.padEnd(42)} ${String(c.total).padStart(7)} ${String(c.approved).padStart(9)} ${String(a.launch).padStart(7)}`,
    );
  }
  const total = bank.questions?.length ?? 0;
  const approved = (bank.questions ?? []).filter((q) => q.status === 'approved').length;
  console.log(
    `${''.padEnd(46)} ${String(total).padStart(7)} ${String(approved).padStart(9)} ${String(launch).padStart(7)}\n`,
  );

  if (errors.length > 0) {
    console.error(`${errors.length} problem${errors.length === 1 ? '' : 's'}:`);
    for (const e of errors) console.error(`  - ${e}`);
    process.exit(1);
  }
  console.log('All questions pass the checks.');
  process.exit(0);
}
