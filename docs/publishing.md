# Publishing & selling the watch face (Google Play)

Reference for *if/when* we want to ship this face — and especially **sell** it — on
Google Play for Wear OS. Captured June 2026; re-verify current details before acting
(this area changes fast). Sources at the bottom.

## TL;DR
- We're already on the **only sellable format**: Watch Face Format (WFF). Since
  **Jan 14, 2026**, Play only accepts WFF faces, and WFF is what enables paid
  options (one-off purchase, IAP, subscriptions). Legacy-format faces lost paid
  support on that date.
- Path is clear; main work is: own signing key → release **AAB** → store listing →
  developer account (+ a closed-testing hurdle for new personal accounts).

## Monetization options
- **Paid app** — single price to download.
- **Free + in-app purchase** — e.g. free base face, unlock colour/style *flavors*.
- **Subscription** — possible, usually overkill for a watch face.
- Google's cut: **~15%** on the first $1M/year for most indie devs (30% above).

## Requirements checklist
1. **Google Play Developer account** — one-time **$25**, no annual fee.
2. ⚠️ **New personal accounts**: must run a **closed test (~12 testers, 14 days)**
   before production publishing. Biggest hurdle. (Source counts vary 12–20 — verify
   in Console. An *organization* account skips this but needs business verification.)
3. **Signed release AAB** — we currently build a *debug*-signed APK. Need our own
   **release keystore** + a `release` build that outputs an `.aab`.
   (Galaxy Store / China wants an APK instead.)
4. **Wear OS quality review** — must pass the hard limits we already respect:
   memory (≤10 MB ambient / ≤100 MB active), **≤15% always-on lit pixels**, plus
   listing rules: **1:1 screenshots, watch-face-only, no device frames**, proper icon.
5. **Opt in to "Manage on Wear OS"** distribution in the Play Console; set up a
   payments/merchant profile for paid apps; target SDK Android 14+ (we're at 35).

## Where this project stands (~80% publish-ready)
- ✅ WFF, resource-only (`hasCode="false"`), standalone, targetSdk 35, passes
  `wff-validator` + `memory-footprint`.
- ⬜ Release **keystore** (currently debug-signed).
- ⬜ `release` build config producing an **AAB** (small `watchface/build.gradle.kts` change).
- ⬜ Real **preview.png** + store screenshots / icon / description.
- ⬜ Developer account + closed-testing process.

## Licensing — clear to sell
- **Rajdhani** font: SIL OFL — free for commercial use, OK to bundle & sell.
- **Material icons** (heart/moon/bolt): Apache 2.0 — fine.
- The **VI design** is the owner's own. No third-party blockers.

## Going commercial → what changes about git/GitHub
See the "Git/GitHub" section in `README.md`/`CLAUDE.md`. Key points:
- **Never commit the release keystore or its passwords.** The keystore is
  irreplaceable — lose it and you can never update the published app. Store it in a
  password manager / secure backup, and gitignore `*.jks *.keystore keystore.properties`.
- Prefer a **private repo** for a commercial product. (Note: WFF is resource-only, so
  the XML is trivially extractable from any published APK — source "secrecy" is
  limited, but private is still sensible.)
- A public repo with **no LICENSE** defaults to "all rights reserved." If selling,
  keep it private or add a proprietary/All-Rights-Reserved notice — do **not** add a
  permissive OSS license that lets others redistribute your paid face.
- Keep secrets (keystore passwords, any keys) out of the tree; for CI use **GitHub
  Secrets**, not committed files.

## Sources
- [Create & distribute a watch face on Google Play](https://support.google.com/googleplay/android-developer/answer/13560201?hl=en)
- [Upcoming changes to Wear OS watch faces (Jun 2025)](https://android-developers.googleblog.com/2025/06/upcoming-changes-to-wear-os-watch-faces.html)
- [Watch Face Format](https://developer.android.com/training/wearables/wff)
- [Play service fees](https://support.google.com/googleplay/android-developer/answer/16954621?hl=en)
- [Wear app quality](https://developer.android.com/docs/quality-guidelines/wear-app-quality)
