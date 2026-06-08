# Samsung Galaxy Watch 8 — Watch Face

A [Watch Face Format](https://developer.android.com/training/wearables/wff) (WFF) watch face
for the Galaxy Watch 8 (Wear OS 6 / One UI 8 Watch). WFF is a declarative XML format — the
watch face is **resources only, no code** (`android:hasCode="false"`). The Wear OS platform
handles rendering and battery optimization.

> Why WFF and not the old Jetpack watch face library: as of January 2026, Google Play only
> accepts new watch faces built with Watch Face Format.

## Project layout

```
watchface/src/main/
├── AndroidManifest.xml                  # hasCode=false; declares format version
├── res/raw/watchface.xml                # ← the watch face design (edit this)
├── res/xml/watch_face_info.xml          # metadata; points to the preview image
├── res/drawable/preview.png             # preview shown in the face picker
└── res/values/strings.xml               # face name + text strings
scripts/                                 # build / validate / deploy helpers
tools/                                   # Google's WFF validator + memory checker
```

- Package / applicationId: `com.avina.watchface`
- Format version: **1** (minSdk 33; runs on all Wear OS 4+). Bump it in
  `AndroidManifest.xml` when you adopt newer WFF features, and pass the matching
  version to `scripts/validate.sh`.

## Prerequisites (already installed on this machine)

- JDK 17 — `/opt/homebrew/opt/openjdk@17`
- Android Studio — `/Applications/Android Studio.app`
- Android SDK — `~/Library/Android/sdk` (platform-tools/adb, platform 35, build-tools 35)

Environment variables (`JAVA_HOME`, `ANDROID_HOME`, `PATH`) were added to `~/.zshrc`.
Open a new terminal to pick them up.

## First-time setup after cloning

`local.properties` and the validator tools are not committed. After cloning:

```bash
echo "sdk.dir=$HOME/Library/Android/sdk" > local.properties   # point Gradle at your SDK
scripts/fetch-tools.sh                                          # download WFF validator + XSD into tools/
```

## The development loop

```bash
scripts/build.sh        # build the debug APK
scripts/validate.sh     # validate XML + check memory footprint (pass format version, e.g. `scripts/validate.sh 1`)
scripts/deploy.sh <WATCH_IP>:<CONNECT_PORT>   # install on the watch + set it active
```

## Test in the emulator (fast iteration)

A Wear OS 6 virtual device named **`watch8`** (large round, matches the Galaxy Watch 8) is
already created. Daily loop:

```bash
scripts/emulator.sh     # launch the virtual watch (leave running in its own terminal)
scripts/preview.sh      # build + validate + install + set active + save preview.png
```

`preview.sh` writes a screenshot to `preview.png` in the project root so you can see the
current render. Pass a format version if you bump it, e.g. `scripts/preview.sh 4`.

You can also open the project in Android Studio (`studio .`) and manage the emulator from
Device Manager if you prefer a GUI.

## Deploy to the watch (over Wi-Fi — watches have no USB port)

1. On the watch: **Settings → About watch → Software**, tap *Software version* ~7×
   to unlock **Developer options**.
2. **Settings → Developer options** → enable **ADB debugging** and **Wireless debugging**.
3. Open **Wireless debugging** → **Pair new device**. It shows an IP, a *pairing* port,
   and a 6-digit code. First time only:
   ```bash
   adb pair <WATCH_IP>:<PAIR_PORT>      # enter the 6-digit code
   ```
4. Back on the Wireless debugging screen, note the IP and the *connect* port, then:
   ```bash
   scripts/deploy.sh <WATCH_IP>:<CONNECT_PORT>
   ```

**After the first pairing you don't pair again.** The watch remembers this Mac (shown under
"Paired devices"). For later deploys, just read the current **IP:connect-port** from the
watch's Wireless debugging screen — the *connect port changes* each time wireless debugging
restarts or the watch reboots — and run `scripts/deploy.sh <IP>:<PORT>` again. Re-pair only
if you revoke authorizations or factory-reset the watch.

Tested watch: **SM_L320** (Galaxy Watch 8, 438×438 round). Both the Mac and watch must stay
on the same Wi-Fi; the watch needs Bluetooth off (or to otherwise be on Wi-Fi, not phone-tethered).

## Publishing (later)

Watch faces ship as their own app on Google Play. You'll need a Google Play Developer
account, a **release** build signed with your own key (replace the debug signingConfig in
`watchface/build.gradle.kts`), and a Play Console listing. See
<https://developer.samsung.com/sdp/blog/en/2024/04/02/publishing-watch-faces-to-the-play-store>
and [`docs/publishing.md`](docs/publishing.md) for the full path (incl. monetization).

## License

© 2026 Nico Toneff. **All Rights Reserved** — see [`LICENSE`](LICENSE). The source is
public for viewing/reference only; not licensed for reuse or redistribution. Bundled
font/icons are under their own licenses — see [`NOTICE.md`](NOTICE.md).
