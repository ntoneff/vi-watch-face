# CLAUDE.md

Watch Face Format (WFF) watch face for the Galaxy Watch 8. **Resource-only** project —
`android:hasCode="false"`, no Kotlin/Java. The design lives entirely in XML.

- **Edit the design:** `watchface/src/main/res/raw/watchface.xml`
- **Build:** `scripts/build.sh`  (Gradle wrapper; needs JDK 17 + Android SDK, both in `~/.zshrc`)
- **Validate:** `scripts/validate.sh <format-version>` — runs Google's WFF validator + memory check. Always run after editing the XML.
- **Deploy:** `scripts/deploy.sh <WATCH_IP>:<PORT>` — installs over Wi-Fi adb and sets the face active.
- Package: `com.avina.watchface`. Format version in `AndroidManifest.xml` (currently 1).

WFF reference: https://developer.android.com/training/wearables/wff
See README.md for full setup and watch-pairing steps.

Reference docs (in `docs/`):
- `best-practices.md` — WFF/Watch 8 constraints (memory, OPR, format versions, design).
- `vi-design-tokens.md` — the VI colour palette / fonts the face is built from.
- `complications.md` — how to discover complication providers on the watch (incl. the
  Samsung Health sleep/stress/SpO₂/etc. ComponentNames) and how to wire one into the face.
- `publishing.md` — what it takes to publish / **sell** the face on Google Play (WFF
  monetization, signing/AAB, the closed-testing hurdle), and how going commercial
  changes the git/GitHub setup (keystore secrets, private repo, licensing).

## Working agreement (read before answering)

The Galaxy Watch 8 (Wear OS 6 / One UI 8 Watch, Exynos W1000) is **very new hardware**,
released mid-2025. Watch Face Format and Wear OS 6 are evolving fast. **Assume the patterns,
APIs, limits, and UI flows in the training data may be outdated or wrong for this device.**

Therefore:

- **Do not generate confident answers when you are not sure.** If you don't actually know,
  say so plainly rather than guessing or filling gaps with plausible-sounding detail.
- **Web-search to validate often.** Before giving advice, version numbers, limits, API/manifest
  details, command syntax, or "how the watch/phone behaves," verify against current sources —
  prefer official ones (developer.android.com, developer.samsung.com, github.com/google/watchface).
  Re-check rather than relying on memory, especially for anything that could have changed since
  the training cutoff.
- **Separate verified from inferred.** When you state something, make clear whether it's
  confirmed by a source, inferred by reasoning, or an assumption to be tested. Flag the
  unconfirmed parts explicitly.
- **Prefer empirical checks when cheap.** If a claim can be settled by building, validating,
  deploying to the emulator/watch, or reading a file, do that instead of speculating.
- **Cite sources** for non-obvious factual claims so they can be re-verified later.
