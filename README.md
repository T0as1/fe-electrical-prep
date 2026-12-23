# FE Electrical Exam Prep

Practice questions and mock exams for the FE Electrical and Computer exam, as an Android, iOS and web app. One Expo (React Native, TypeScript) codebase; the question bank ships inside the app as JSON; no server and no accounts in version 1.

Not affiliated with or endorsed by NCEES. All questions are original.

The code is public so that GitHub Pages can host the site, not because it is open source: no license is granted. The question bank, the explanations and the app are © 2026 Omar Ali Sayed, all rights reserved, and may not be copied or reused.

The plan, pricing, timeline and rules live in the launch-plan doc; this file is only about running the code.

**Live on the web:** https://t0as1.github.io/fe-electrical-prep/ (GitHub Actions rebuilds it on every push to `main` and publishes it to the `gh-pages` branch, which Pages serves; the beta shows draft questions, see `.github/workflows/web.yml`).

## Run it on your phone (first time, about 15 minutes)

1. Install [Node.js LTS](https://nodejs.org) and [Git](https://git-scm.com) on the laptop.
2. Install **Expo Go** from Google Play (or the App Store) on your phone.
3. In a terminal:

   ```sh
   git clone https://github.com/T0as1/fe-electrical-prep.git
   cd fe-electrical-prep
   npm install
   npx expo start
   ```

4. Scan the QR code in the terminal with Expo Go (Android: inside the Expo Go app; iPhone: with the camera). Phone and laptop must be on the same Wi-Fi. If the phone cannot connect, run `npx expo start --tunnel` instead.

Every later time: `git pull`, then `npx expo start`. Run `npm install` again only when `package.json` changed.

To look at it in a browser instead: `npx expo start --web`.

## Commands

| Command             | What it does                                                                                   |
| ------------------- | ---------------------------------------------------------------------------------------------- |
| `npx expo start`    | Dev server for Expo Go and the browser                                                         |
| `npm run validate`  | Checks every question in the bank and prints the count per area                                |
| `npm run typecheck` | TypeScript check                                                                               |
| `npm run lint`      | ESLint with Expo's rules                                                                       |
| `npm run check`     | All three of the above, run before every commit (the deploy runs it too)                       |
| `npm run build:web` | Exports the web app to `dist/` (set `EXPO_PUBLIC_INCLUDE_DRAFTS=1` to include drafts)          |
| `npm run serve:web` | Serves `dist/` locally the way GitHub Pages will, at http://localhost:8787/fe-electrical-prep/ |

Store purchases (RevenueCat) need a development build, not Expo Go; that comes with `npx eas-cli@latest build --platform android --profile development`. The build profiles are in `eas.json` (development, preview APK, production).

`python3 tools/brand/make_icons.py` redraws the app icon, the Android adaptive and themed icons, the splash mark, the favicons and the Open Graph card from the robot, so a change to Volt only needs one command.

## Web keyboard shortcuts

In practice: A to D (or 1 to 4) answer, Enter, → or N moves on. In an exam: A to D pick (again to clear), ← and → move, F flags, Esc closes the question grid. The hints under the options only show on the web.

## Notation in questions

Stems, options and explanations use a light notation that `src/ui/RichText.tsx` renders as real sub- and superscripts: `V_DS`, `R_{eq}`, `x^2`, `e^(−t/τ)`. The same rule draws labels in the figures (`tools/bank/fig.py`), so a symbol reads the same in the text and in the diagram. Unicode sub- and superscripts (`10⁻⁶`, `I₁`) are fine too.

## Courses and lessons

An area becomes a course once its chapters have lessons. A lesson (`src/data/courses/<area>.json`, written by `tools/course/<area>.py` with figures from `fig.py`) is a chain of small steps the student taps through, never a page of text: an `idea` (a few sentences and a picture), an `example` revealed one line at a time, a `check` (two to four options, instant feedback, an optional hint) and a closing `recap`. Two more step kinds carry the teaching: a `story` (where the idea came from, with a year badge) and a `sim`, which mounts one of the playgrounds in `src/learn/sims` (Ohm's law loop with moving charges and a lamp, a KCL junction, a KVL walk with a voltage tally; sliders in `src/ui/Slider.tsx`). Volt narrates every idea, story and playground in a speech bubble (`src/learn/VoltSays.tsx`), each with a Listen control that reads it aloud through `expo-speech` (`src/learn/speech.ts`). `src/learn/sound.ts` synthesizes the feedback sounds and the playground hum with the Web Audio API on the web (no files; a switch in Settings), and is a no-op on the phone for now. The lesson screen (`src/app/lesson/[area]/[chapter].tsx`) records the furthest step reached, so the beta shows where people stop. Each chapter of a course runs Lesson → Practice (the chapter's questions, easy to hard, `mode=chapter`) → Quiz (`src/app/quiz/[area]/[chapter].tsx`: five questions, at most one wrong passes a short quiz, a fail points back to the lesson). Lessons earn 30 XP and a first quiz pass 40 (`XP` in `src/game/rules.ts`); passes are kept in `progress.courses`. In a course area the whole of chapter 1 is free (`COURSE_AREAS` in `src/data/course-areas.ts`). The checker validates every lesson file.

## Chapters

Every area is a short course. `src/data/chapters.json` lists its chapters in teaching order, each as a list of question topics (the `topic` field), and `src/data/bank.ts` orders the area by chapter, then by difficulty inside the chapter, then by the order the chapter lists its topics. Everything that walks an area follows that order: the area screen (numbered sections with progress), Next on the question screen (which announces the next chapter), the Continue row, and the free sample, which is the start of chapter 1 of every area. The validator refuses a question whose topic is not in a chapter of its area, so a new topic has to be placed before it can ship.

## Figures

A question may carry `figure: {svg, width, height, alt}`. The SVGs are drawn in code by `tools/bank/fig.py` (resistors, sources, op amps, transistors, gates, flip-flops, block diagrams, axes and plots), rendered by `src/ui/Figure.tsx`, recoloured for dark mode, and open enlarged on a tap. The validator checks that every figure is well-formed and has alt text.

## Learning: Daily 10, review queue, pace

`src/store/progress.ts` keeps one record per question answered (`picked`, `correct`, `at`, `box`, `due`, `tries`, `secs`). Every answer moves the question through Leitner boxes: a right answer goes up one box, a wrong one back to box 0, and the next review falls due 1, 3, 7, 14, 30 or 60 days later (`REVIEW_INTERVALS`). The home screen's Today card offers a **Daily 10** (a mix drawn in exam proportions, never-answered questions first, the same ten all day for a given device: `dailyMix` is seeded from the date), a **Review** of everything due (misses first, then the longest overdue), and a Continue row. Sessions run through `src/store/queue.ts`; the question screen takes `mode=queue` and ends with a score card. The question screen also times each answer and shows it against the exam's pace of 2:55 a question (`averagePace` once three answers are timed), and the Today card names the weakest areas (`weakestAreas`, at least three answers each).

Progress stays on the device. **Settings → Move your progress to another device** shows a transfer code (`FEPREP1.` + base64 JSON of the whole progress record) that can be pasted into another device, which replaces that device's progress; `normalizeProgress` accepts older records without the review fields.

## The game layer

Everything in `src/game/` is a pure function of the saved progress, so nothing can drift from the answers themselves. Answers earn XP (10, 15 when right, 25 for a first-try right answer; mock exams 2 a question plus 50 for a pass); levels need 100, 250, 450, 700… XP (`xpForLevel`); the robot gains a build stage at levels 1, 3, 6, 10 and 15; a day with 5+ answers counts toward the streak; an area shows up to five mastery stars from coverage and accuracy; achievements unlock cosmetics (paint, hats, faces, extras) for the robot, which is drawn from layered SVG parts in `Robot.tsx`. Numbers live in `rules.ts` and are the place to tune.

## Free, Pro and payments

Free: the first few questions of every area (`free` in `src/data/areas.json`, 30 in all) and a 20-question mini exam drawn from them. Pro: the whole bank and exams of 55 and 110 questions.

On the web, Pro is a license key sold through [Polar](https://polar.sh) (merchant of record: it handles payment and sales tax, and pays out to an Egyptian bank through Stripe Connect). The app checks keys against Polar's public validation endpoint, so there is no server of ours. To switch sales on: create the Polar organization and three products (monthly subscription, 3-month and 6-month one-time passes), each with a License Keys benefit (the passes with an expiry of 90 and 180 days), then paste the organization id and the three checkout links into `src/pro/config.json` and push. Until then the Pro screen says "Not on sale yet". On Android and iOS, Pro will go through the stores via RevenueCat; `storeEntitlement()` in `src/pro/entitlements.ts` is where that plugs in.

## Layout

```
app.json                     app name, package name, icons, splash
src/app/                     screens (Expo Router: one file per screen)
  _layout.tsx                the root stack: the tabs, with the focused screens pushed on top
  +html.tsx                  the HTML shell of the web pages
  (tabs)/_layout.tsx         the four tabs: Today, Learn, Exam, the robot
  (tabs)/index.tsx           Today: Daily 10, review due, continue, the robot card
  (tabs)/learn.tsx           Learn: the 17 areas in four sections, each a course of chapters
  (tabs)/exam.tsx            pick an exam size; past exams
  (tabs)/robot.tsx           the robot: level, upgrades, cosmetics, achievements
  area/[id].tsx              one area: numbered chapters, each easy to hard; a course syllabus when lessons exist (pre-rendered per area)
  lesson/[area]/[chapter].tsx a lesson, one step at a time
  quiz/[area]/[chapter].tsx  the chapter quiz
  question/[id].tsx          one question: answer, explanation, next (pre-rendered per question)
  exam/run.tsx               the timed exam
  exam/result/[id].tsx       score, results by area, review every question
  pro.tsx                    plans, license key
  settings.tsx               about, transfer code, reset, privacy, contact
src/home/TodayCard.tsx       the Today card (Daily 10, review due, continue, pace, weak spots)
src/learn/                   the teaching layer: Volt the narrator, read-aloud, sounds, the playgrounds (sims/)
src/data/areas.json          the 17 exam areas, official ranges, bank targets, free counts, Learn sections
src/data/chapters.json       every area's chapters in teaching order, as lists of question topics
src/data/courses/            the lessons of each course, one JSON file per area (written by tools/course)
src/data/courses.ts          course and lesson lookups; src/data/lessons.ts documents the step kinds
src/data/chapters.ts         chapter lookups; src/data/bank.ts orders each area by chapter, then easy to hard
src/data/bank/questions.json the question bank
src/data/types.ts            the question record, documented
src/data/bank.ts             loads the bank (drafts in development and in the web beta) in study order
src/exam/                    exam generator (exam proportions, timing) and the in-progress session
src/game/                    XP, levels, streaks, mastery, achievements, cosmetics (rules.ts); the robot (Robot.tsx)
src/pro/                     free/Pro entitlements, Polar license keys, config.json
src/store/                   progress saved on the device (AsyncStorage; localStorage on the web): answers, review boxes, Daily 10, the session queue, transfer codes
src/ui/                      shared components: Screen, Card, Button, Options, Figure, RichText, Chip, tab icons, keyboard shortcuts
src/theme.ts                 colours, spacing and the display font, light and dark
public/                      copied as-is into the web build: privacy.html, robots.txt, fonts, favicons, og.png
assets/images/               app icon, Android adaptive and themed icons, splash mark (generated)
store/                       store listing text and the beta launch posts
scripts/validate-bank.mjs    the bank checker behind npm run validate
scripts/sitemap.mjs          sitemap.xml and 404.html for the web build
tools/bank/                  the Python generators that wrote the bank (arithmetic computed in code); fig.py draws the figures; rewrite_*.py rewrote the weakest originals in place; balance_answers.py spreads the answer letters
tools/course/<area>.py       writes the lessons of a course, figures drawn with fig.py
tools/brand/make_icons.py    draws every icon and the share card from the robot
.github/workflows/web.yml    builds and deploys the web app to GitHub Pages
eas.json                     Expo build profiles for the store apps
```

## Adding questions

Questions are reviewed in the spreadsheet, then added to `src/data/bank/questions.json` as records of the shape in `src/data/types.ts`. Rules the checker enforces: ids look like `area-001` and never change once published; exactly four distinct options; the answer is an index 0 to 3; a worked explanation that states the correct option's number; a Reference Handbook topic; consistent typography (true minus signs, no doubled spaces or periods, no space before punctuation); approved questions carry `reviewedBy` and `reviewedOn`; no question mentions NCEES. Only approved questions ship in production builds.

Bump `version` in `questions.json` whenever a published question changes.
