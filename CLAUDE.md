# HSE Check: guide for Claude Code

Offline mobile app for construction and landslide-prone sites: crew register with PPE colours, daily photo roll call, landslide watch, PDF reports, and an HSE officer (admin) account. Plain HTML, CSS and JavaScript in one file, with no framework. It ships as an Android/iOS app (Capacitor 8), an installable web app (PWA), and a Claude artifact.

Owner: Engr. Imaad Ullah Khan Yameen · MIT licence · GitHub: `Danger-Khan/HSE-App` (branch `main`).

## Golden rule
**Edit `src/app.html`, then run `npm run build`.** Never hand-edit `www/index.html` or `dist/artifact/index.html`; the build overwrites them (VS Code opens them read-only).

`scripts/build.mjs` fills four placeholders in `src/app.html`:

| Placeholder | `www/index.html` (app) | `dist/artifact/index.html` (Claude) |
|---|---|---|
| `%%TARGET%%` | `app` | `artifact` |
| `%%ASSETS%%` | local fonts, manifest, icons, `vendor/native.js` | Google Fonts links |
| `%%PDF_LIB%%` | `vendor/jspdf.umd.min.js` | jsPDF 2.5.1 from cdnjs |
| `%%VIEWPORT_EXTRA%%` | `, viewport-fit=cover` | (empty) |

## Commands
- `npm run build` builds both outputs (needs Node only).
- `npm run dev` builds, then serves `www` at http://localhost:8080.
- `npm test` runs `python tests/e2e.py`: 16 browser checks of the full flow. One-time setup: `pip install playwright pillow`, then `python -m playwright install chromium`. Run it after every change; it must end with `0 failed`.
- `npm run android` / `npm run ios` build the local native projects (need Android Studio or Xcode). `npm run sync` copies `www` into them.
- APK without Android Studio: push to `main`. `.github/workflows/build-android.yml` builds the APK on GitHub Actions; download it from the run's Artifacts. The `packages: 'platform-tools'` line is required: the action's default asks for a removed SDK package and fails.

## Layout of `src/app.html`
CSS first: theme variables use `light-dark()`, and `:root[data-skin=…]` blocks give 6 themes (auto, light, dark, midnight, sun, hivis). Then the HTML shell (header, tabs, 4 views: `#v-today`, `#v-crew`, `#v-site`, `#v-reports`), then one `<script>` block in sections, in this order:
1. **Data constants**: `PPE` (items and colour palettes), `ROLES` (suggested helmet colours), `LANDSLIDE` signs (`crit` marks critical ones), `CONTROLS`, `LEVELS`, `SKINS`. `suggest()` gives the landslide level: any critical sign or 3+ signs means stop; 1–2 signs, heavy rain or rain in 24 h means watch.
2. **Device storage**: `makeLocal()` is an IndexedDB store with the same API as Claude's `db` (doc/collection/where/onSnapshot), plus blob storage for photos. `localDL` saves files: the Capacitor share sheet in the native app, otherwise `<a download>`.
3. **Storage**: `write()` is a single write queue. `startDb()` / `subDate()` subscribe to the records.
4. **Photos**: `compress()` scales to 1100 px, JPEG q 0.72, and stamps name, date and time. Photo reference prefixes: `a:` Claude asset, `d:` data-URL doc in the db (fallback), `l:` local IndexedDB blob.
5. **HSE officer account**: password hashed with PBKDF2-SHA-256, 150k rounds; recovery code; `requireAdmin()` gates protected actions; signs out after 15 min without activity.
6. **Permission pop-ups**: `openPicker()` explains the camera before the OS prompt; `askPersist()` asks to keep storage.
7. Themes and settings (with the help, privacy and licence texts), routing (`#today` and the other tab hashes), render functions, the check sheet, the crew sheet, site conditions (autosave), reports and summary, backup export and import, PDF building (jsPDF), events, then `init()`.

## Data model (paths in the db)
- `crew/{id}`: `{name, role, idno, company, phone, emerg, blood, induct, photo, left, ppe:{helmet|vest|goggles|shoes|ear:{on,color,size,date}}}`
- `checks/{YYYY-MM-DD}_{personId}`: `{date, personId, name, role, assigned:{k:colour}, status:{k:'worn'|'missing'|'damaged'}, fit, action, remark, photo, time, by}`
- `days/{YYYY-MM-DD}`: `{weather, rain24, slide:{k:true}, levelOverride, controls:{k:'yes'|'no'|'na'}, tbtTopic, incidents, notes, photos:[{ref,cap,w,h}], level}`
- `config/site`: project details. `config/admin`: officer account (password hashes, optional `photo` data URL). `photos/{id}`: `{d: dataURL}` fallback.

## Rules when changing code
- Put any stored or typed text into HTML only through `esc()`. Put text into PDFs only through `ps()`: jsPDF's built-in fonts are Latin-1, so other characters print as `?`.
- Keep it one self-contained file with no new frameworks. jsPDF is the only library.
- Touch targets at least 44 px, inputs 16 px, no sideways scrolling from 320 px to desktop (the test checks 320, 768 and 1280).
- Colours come from CSS variables, so all 6 themes must still read well. Primary buttons use `--blueBg` / `--onPri`.
- New officer-only actions call `await requireAdmin()` first.
- On a release, raise `VERSION` in `src/app.html`, `VERSION` in `www/sw.js` and `version` in `package.json` together.

## Other files
- `native/native.js` is the Capacitor bridge (Filesystem and Share). It is bundled into `www/vendor/native.js` with `npm run build:native` after `npm install`.
- `scripts/patch-native.mjs` adds camera permission strings to `android/` and `ios/` after `cap add`, and the Android home-screen widget from `native/widget/` (counts only, fed by `feedWidget()`). Keep Gradle 8.14.3 in `android/`: 9.6 and later break the Android plugin used here.
- `tools/walkthrough/` holds `film.py`, which re-films `media/HSE_Site_Check_Walkthrough.mp4` from the real app (needs ffmpeg), and `mix.py`, which syncs a one-take narration MP3 to the scenes.
- `dist/artifact/index.html` is the Claude artifact version. Claude republishes it to the existing artifact when asked; editing it here doesn't change the published page.
- `docs/` holds the user guide, publishing guide, store listing, privacy policy and security notes. `store/` holds the store graphics and screenshots.
