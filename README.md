# FE Electrical Exam Prep

Practice questions and mock exams for the FE Electrical and Computer exam, as an Android, iOS and web app. One Expo (React Native, TypeScript) codebase; the question bank ships inside the app as JSON; no server and no accounts in version 1.

Not affiliated with or endorsed by NCEES. All questions are original.

The plan, pricing, timeline and rules live in the launch-plan doc; this file is only about running the code.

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

| Command | What it does |
|---|---|
| `npx expo start` | Dev server for Expo Go and the browser |
| `npm run validate` | Checks every question in the bank and prints the count per area |
| `npm run typecheck` | TypeScript check |
| `npm run check` | Both of the above, run before every commit |

Purchases (RevenueCat) need a development build, not Expo Go; that comes in build week with `npx eas-cli@latest build --platform android --profile development`.

## Layout

```
app.json                     app name, package name, icons, splash
src/app/                     screens (Expo Router: one file per screen)
  _layout.tsx                navigation stack
  index.tsx                  home: the 17 areas with their question counts
  area/[id].tsx              questions in one area
  question/[id].tsx          one question: answer, explanation, next
src/data/areas.json          the 17 exam areas, official ranges, bank targets
src/data/bank/questions.json the question bank
src/data/types.ts            the question record, documented
src/data/bank.ts             loads the bank (drafts only in development builds)
src/theme.ts                 colours and spacing, light and dark
scripts/validate-bank.mjs    the bank checker behind npm run validate
```

## Adding questions

Questions are reviewed in the spreadsheet, then added to `src/data/bank/questions.json` as records of the shape in `src/data/types.ts`. Rules the checker enforces: ids look like `area-001` and never change once published; exactly four distinct options; the answer is an index 0 to 3; a worked explanation; a Reference Handbook topic; approved questions carry `reviewedBy` and `reviewedOn`; no question mentions NCEES. Only approved questions ship in production builds.

Bump `version` in `questions.json` whenever a published question changes.
