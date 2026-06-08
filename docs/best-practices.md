# Watch Face Format (WFF) Best Practices — Galaxy Watch 8

*Compiled June 2026 from official sources (developer.android.com, developer.samsung.com,
google/watchface) plus hardware specs. See "Sources" at the end.*

## 1. Galaxy Watch 8 hardware (what matters for design)

- Round **Super AMOLED**, ~327 PPI:
  - **40mm / Classic**: 1.34", **438 × 438 px**
  - **44mm**: 1.47", **480 × 480 px**
- **Design canvas:** use a **virtual 450 × 450** in WFF. `width`/`height` are a coordinate
  space, not physical pixels — the platform scales to each device. Round = circle-cropped;
  design within the circle.
- **3,000 nits peak.** AMOLED is per-pixel emissive → **true black = pixels off = zero power**.
  Black background both saves battery and is a quality requirement.
- **Chipset:** Exynos W1000 (3nm). Plenty for WFF; the point of WFF is staying in the
  platform's power-optimized/offloaded render path, not raw horsepower.
- ⚠️ Confirm: GW8 **Classic** panel size (sources disagreed — 438×438 vs a larger ~46mm panel).

## 2. Battery & performance — the two hard gates

These are tested and cause Play **rejection** if exceeded:

- **Ambient pixel limit (OPR): ≤ 15% of pixels lit**, averaged. Tested at ~10-min intervals
  across a simulated day; every sample must pass. (White=100%, black=0%, RGB linear.)
- **Memory: ambient ≤ 10 MB, interactive ≤ 100 MB.** Only bitmaps/fonts/XML layers count.
  - Decompressed size matters: RGBA8888 = 4·w·h bytes. A 3 KB blank full-screen PNG can
    decompress to 750+ KB at 450×450.
  - Ambient assumes up to **3 full-screen layers** (background, moving parts, rest).
  - **Bitmap fonts usually dominate ambient memory** — prefer vector/system fonts.

Optimization techniques:
- Crop/resize bitmaps to exact size; deduplicate (reference one image multiple times).
- **Place hands & complications last in XML** — draw order lets the system drop a whole
  layer from the ambient calculation.
- Animate by changing properties in a **fixed bounding box**, not by translating images.
- Use vector `Arc`/`Line`/`Rectangle` + tag expressions for progress instead of frame sequences.
- In ambient: hide seconds & dynamic detail (two `TimeText` blocks — `hh:mm:ss` active vs
  `hh:mm` ambient, toggled via `Variant`).
- Avoid solid white/large color blocks in ambient (burn-in); design tolerant of the few-pixel
  burn-in shift the system applies.

## 3. WFF specifics & gotchas

- **Format version ↔ features ↔ minSdk** (declare in manifest property
  `com.google.wear.watchface.format.version`):
  - **v1**: base — style editing, groups, complications, tag expressions.
  - **v2**: flavors, weather, goal-progress & weighted complications, heart-rate source.
  - **v3**: auto-sizing text, blend modes, more time-zone sources.
  - **v4 (latest)**: user-selected photos, ambient enter/exit transitions, broader color
    transforms, `Reference` element. **≈ Wear OS 6 / API 36** (GW8 ships Wear OS 6).
  - **Rule:** pick the **lowest version** that covers the features you need (wider device
    reach), and match `minSdkVersion` to it.
  - ⚠️ Confirm v4→API 36 mapping in your installed SDK (not printed in official release notes).
- **Structure:** `WatchFace(width/height) > Scene > Group/Part*`. Use `Variant mode="AMBIENT"`
  to toggle alpha/state; two groups (interactive vs ambient) toggled alpha 0/255 is the
  recommended low-overhead pattern.
- **Metadata** (`res/xml/watch_face_info.xml`): `Preview` required; also `Category`,
  `AvailableInRetail`, `MultipleInstancesAllowed`, `Editable`, `FlavorsSupported`. Set a
  representative `PREVIEW_TIME` (e.g. 10:08:32).
- **Multi-shape:** optional `res/xml/watch_face_shapes.xml`; **max 10 `<WatchFace>` elements**;
  source XML ≤ 10 MB.
- **Complications:** **max 8 slots.** Support multiple types per slot (SHORT_TEXT most common);
  match geometry to data (Arc for RANGED_VALUE/GOAL_PROGRESS). Provide sensible default
  providers; handle optional title/image gracefully.
- **User config:** `BooleanConfiguration`, `ListConfiguration`, `ColorConfiguration`.
  **Flavors (v2+)** bundle curated presets — offer a few, don't force every permutation.
- **Fonts/locale:** `hourFormat="SYNC_TO_DEVICE"` for 12/24h; localize strings with
  default + localized variants. Custom fonts in `res/font/`.
- **Tooling (wire into CI):** `wff-validator.jar <version> watchface.xml`;
  `memory-footprint.jar --watch-face app.apk --ambient-limit-mb 10 --active-limit-mb 100`;
  `wff-optimizer` (google/watchface) auto-applies optimizations. Fail builds that exceed limits.

## 4. Design quality

- **Glanceable:** seconds-long reads; surface the one key data point, not a dashboard.
- **Round margins:** round has ~22% less usable area than square — design round-first, generous
  margins, **no edge clipping**. Min circle target 192dp.
- **Type sizes:** essential text ≥ 12sp, non-essential ≥ 10sp; high-contrast pairs.
- **Mandatory:** clearly show time of day; **black background**.
- One UI 8 Watch mirrors Google's rules; no GW8-unique mandatory design rule found.

## 5. Publishing

- **WFF-only:** since Jan 2025 new faces must be WFF. **Jan 14, 2026:** legacy faces can no
  longer be installed/updated from Play (existing installs keep working). WFS users need
  Watch Face Studio ≥ 1.8.7. GW8 (Wear OS 6) runs **only** WFF faces.
- **Package:** standalone, **resource-only** App Bundle (`hasCode=false`), separate from any
  companion app. Must be a **signed release** build (debug isn't publishable).
- **Target SDK:** Android 14+ for new submissions (since Aug 31, 2025).
- **Listing:** screenshots **1:1**, watch-face-only, **no device frames**; show customization.
- **Common rejections:** >15% ambient OPR; over memory limits; >8 complications; non-black
  background; unclear time; edge clipping; outdated target SDK; framed/non-1:1 screenshots.

## Sources

- Watch Face Format: overview <https://developer.android.com/training/wearables/wff>,
  setup <https://developer.android.com/training/wearables/wff/setup>,
  memory <https://developer.android.com/training/wearables/wff/memory-usage>,
  ambient <https://developer.android.com/training/wearables/wff/ambient>,
  release notes <https://developer.android.com/training/wearables/wff/release-notes>,
  complications <https://developer.android.com/training/wearables/wff/complications>,
  user config <https://developer.android.com/training/wearables/wff/personalization/user-configurations>
- Wear app quality <https://developer.android.com/docs/quality-guidelines/wear-app-quality>
- Always-on <https://developer.android.com/training/wearables/always-on>
- Design for wearables <https://developer.android.com/design/ui/wear/guides/get-started/design-for-wearables>
- Play changes (Jun 2025) <https://android-developers.googleblog.com/2025/06/upcoming-changes-to-wear-os-watch-faces.html>
- google/watchface tools <https://github.com/google/watchface>
- Samsung WFF blog <https://developer.samsung.com/sdp/blog/en/2025/08/14/building-a-watch-face-with-watch-face-format>
- Samsung AOD guide <https://developer.samsung.com/watch-face-studio/user-guide/always-on.html>
- Exynos W1000 <https://semiconductor.samsung.com/processor/wearable-processor/exynos-w1000/>
- GSMArena GW8 <https://www.gsmarena.com/samsung_galaxy_watch8-13997.php>
- Play Console — watch faces <https://support.google.com/googleplay/android-developer/answer/13560201?hl=en>
