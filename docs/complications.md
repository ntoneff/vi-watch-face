# Complications on the Galaxy Watch 8 — discovery & wiring

How to find what data a watch face can pull in via **complications**, and the
providers actually present on this Watch 8 (model SM_L320, Wear OS 6 / One UI 8 Watch).

## Why complications
Watch Face Format has **no data source** for most health metrics. The only built-in
`[...]` sources are time/date, battery, **steps** (`STEP_COUNT/STEP_GOAL/STEP_PERCENT`)
and **heart rate** (`HEART_RATE`). Everything else — **sleep, stress, SpO₂, water,
calories, exercise, weather, calendar, etc.** — is only available through a
**complication slot** filled by an app that publishes a *complication data source*.
(See [best-practices.md](best-practices.md) for the full source list.)

## Discovery method (reproducible)

Watch connected over Wi-Fi adb (`scripts/deploy.sh` pairing). Then:

**1. List every complication provider installed on the watch** — gives the ComponentName:
```bash
adb -s <WATCH> shell cmd package query-services \
  -a android.support.wearable.complications.ACTION_COMPLICATION_UPDATE_REQUEST \
  | grep -E '^[[:space:]]*name=.*Service'
# (newer apps may use: androidx.wear.watchface.complications.datasource.action.COMPLICATION_UPDATE_REQUEST)
```

**2. Read a provider's supported types** from its manifest meta-data:
```bash
adb -s <WATCH> shell pm path <package>                 # find the apk
adb -s <WATCH> pull <path>/base.apk /tmp/x.apk
$ANDROID_HOME/build-tools/36.0.0/aapt2 dump xmltree /tmp/x.apk --file AndroidManifest.xml \
  | grep -iA20 '<ServiceName>'
# look for meta-data: android.support.wearable.complications.SUPPORTED_TYPES
#                      android.support.wearable.complications.UPDATE_PERIOD_SECONDS
```

ComponentName + SUPPORTED_TYPES = everything needed to declare a WFF slot and
(optionally) hardwire a default provider.

## Samsung Health providers (package `com.samsung.android.wear.shealth`)

All use action `…ACTION_COMPLICATION_UPDATE_REQUEST` and permission
`com.google.android.wearable.permission.BIND_COMPLICATION_PROVIDER`.

| Metric | Service class (under the package) | Supported types |
|---|---|---|
| **Sleep** | `.complications.sleep.SleepComplicationProviderService` | **ICON, SHORT_TEXT, LONG_TEXT** ✓verified |
| Water | `.complications.water.WaterComplicationProviderService` | ICON, SHORT_TEXT, LONG_TEXT ✓verified |
| Food | `.complications.food.FoodComplicationProviderService` | ICON, SMALL_IMAGE ✓verified |
| Steps | `.complications.steps.StepsComplicationProviderService` | (query to confirm) |
| Heart rate | `.complications.heartrate.HeartrateComplicationProviderService` | (query to confirm) |
| Stress | `.complications.stress.StressComplicationProviderService` | (query to confirm) |
| Breathe | `.complications.stress.BreatheComplicationProviderService` | (query to confirm) |
| Blood oxygen (SpO₂) | `.complications.spo2.BloodOxygenComplicationProviderService` | (query to confirm) |
| Body composition | `.complications.bodycomposition.BodyCompositionComplicationProviderService` | (query to confirm) |
| Daily activity | `.complications.dailyactivity.DailyActivityComplicationProviderService` | (query to confirm) |
| Women's health | `.complications.womenhealth.WomenHealthComplicationProviderService` | (query to confirm) |
| Together | `.complications.together.TogetherComplicationProviderService` | (query to confirm) |
| Exercise (many) | `.complications.exercise.Exercise*ComplicationProviderService` (Running, Cycling, Walking, Hiking, Treadmill, Swimming, Bike, Elliptical, CircuitTraining, WeightMachine, OtherWorkout, Workout) | (query to confirm) |

**Sleep specifics:** SHORT_TEXT/ICON/LONG_TEXT only — **no `RANGED_VALUE`**, so a sleep
*fill-ring* is not possible from this provider; it renders as icon + short text
(e.g. last night's duration/score), refreshed on-demand (`UPDATE_PERIOD_SECONDS=0`,
≈once a day after waking).

## Other notable providers on this watch

- **System (`com.google.android.clockwork.sysui.experiences.complications.providers.*`)**:
  `BatteryProviderService`, `DayAndDateProviderService`, `DayOfMonthProviderService`,
  `DayOfWeekProviderService`, `SunriseSunsetProviderService`,
  `UnreadNotificationsProviderService`, `WorldClockProviderService`.
- **Samsung weather (`com.samsung.android.watch.weather.complication.*`)**:
  `WeatherComplicationService`, `FeelsLikeTempComplicationService`,
  `PrecipitationComplicationService`, `UvIndexComplicationService`,
  `SunriseSunsetComplicationService`. ← this is the route to **weather** (no WFF source).
- **Samsung utilities**: alarm, timer, stopwatch, calculator, compass barometer,
  buds, camera, media, world clock, reminder, routines, calendar D-Day, call history.
- **Google / 3rd-party** (if installed): Calendar, Gmail, Maps, Assistant, Outlook,
  Spotify, WhatsApp, AllTrails, BizCal.

## Wiring a complication into the WFF face

1. Declare a `ComplicationSlot` (bounding box + supported `Complication` types that
   intersect the provider's — e.g. `SHORT_TEXT` for sleep).
2. Optionally set a **default provider** (DefaultProviderPolicy → the ComponentName +
   default type) so it's pre-filled; otherwise the user picks it in the on-watch /
   Galaxy Wearable complication picker.
3. Render the returned fields (`TEXT`, `TITLE`, `MONOCHROMATIC_IMAGE`/`ICON`, or for
   `RANGED_VALUE`: value/min/max → an Arc).
4. Validate with `tools/wff-validator.jar`; max **8 complication slots** per face.

## ⚠️ Gotcha: a bad complication slot crash-loops the face

A first attempt to add a `ComplicationSlot` (sleep probe, default provider = Samsung
Health sleep, rendering `[COMPLICATION.TEXT]`) **passed `wff-validator` but crash-looped
the watch-face runtime on the real watch** — the face visibly *blinked* (render → crash →
reload). Reverting the slot restored it immediately. Logcat had already rolled, so the
exact cause wasn't captured.

Takeaways for next time:
- **Validator passing ≠ runtime-valid.** Complications have runtime requirements the XSD
  doesn't enforce.
- **Test complications on the emulator first, never debug them on the real watch** — a
  crash-loop on-wrist is disruptive. (The emulator can inject test complication data.)
- **Copy the known-good pattern** from Google's official sample
  (`wear-os-samples/WatchFaceFormat/Complications`) exactly, rather than hand-rolling.
- Suspects to check: inner Part coordinate frame (relative vs absolute to the slot),
  `DefaultProviderPolicy` attributes (the `defaultSystemProvider="EMPTY"` combo),
  literal `[ ]` inside the `Template`, and whether each `supportedTypes` entry needs a
  matching `<Complication type=...>` child.

Refs: [Add complications (Android)](https://developer.android.com/training/wearables/wff/complications) ·
[Complication types](https://developer.android.com/training/wearables/wff/complication/complication) ·
[Build custom complications (Samsung)](https://developer.samsung.com/sdp/blog/en/2025/09/09/build-custom-complications-for-galaxy-watch)
