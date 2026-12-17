# HSE Check

[![Version](https://img.shields.io/badge/version-1.2.0-0b4f96)](CHANGELOG.md)
[![Test](https://github.com/Danger-Khan/HSE-App/actions/workflows/test.yml/badge.svg)](https://github.com/Danger-Khan/HSE-App/actions/workflows/test.yml)
[![Build Android app](https://github.com/Danger-Khan/HSE-App/actions/workflows/build-android.yml/badge.svg)](https://github.com/Danger-Khan/HSE-App/actions/workflows/build-android.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-334155)](LICENSE)
[![Platforms](https://img.shields.io/badge/platforms-Android%20%C2%B7%20iOS%20%C2%B7%20web-1b6fd1)](#install)

A daily PPE roll call and site-safety app for construction and landslide-prone sites, built for
HSE officers and supervisors. It works offline, and every record stays on the phone.

![HSE Check feature graphic](store/feature-graphic-1024x500.png)

| Roll call | Check a worker | Landslide watch | PDF reports |
| --- | --- | --- | --- |
| ![Roll call](store/screenshots/android-phone-1-roll-call.png) | ![Check a worker](store/screenshots/android-phone-2-check-worker.png) | ![Landslide watch](store/screenshots/android-phone-3-landslide-watch.png) | ![PDF reports](store/screenshots/android-phone-4-pdf-reports.png) |

## Features

- **Crew register.** Each person's details and the PPE issued to them, with its colour: helmet,
  hi-vis coat, goggles, safety shoes and earplugs.
- **Daily photo check.** Photograph each worker, mark each item Worn, Missing or Damaged, and record
  whether they are fit for work. Photos are compressed and stamped with the name, date and time.
- **Landslide watch.** Weather, nine warning signs and a suggested level (Normal, Watch or Stop work),
  ten site controls, incidents, notes and site photos.
- **Site type checks.** Building, road, excavation, cliff, mountain, riverside, over water, flat ground
  and tunnel, each with its own checklist, included in the daily report.
- **PDF reports.** A daily report, one person's full record, and a crew and PPE register. **Copy summary**
  gives a WhatsApp-ready text version.
- **HSE officer account.** The officer is the admin: only they can change the crew, PPE issue and
  project details, clear checks or make backups. Supervisors can still do the daily checks.
  The password is stored only as a salted one-way hash, with a recovery code.
- **Android home-screen widget.** People checked today, PPE issues and slope level. Counts only, no names.
- **Works offline.** No account with the developer, no ads, no analytics. Move records to a new phone
  with a backup file, photos included.
- **Six themes, any screen.** From a 320 px phone to a desktop, including a high-visibility theme.

Privacy policy: https://danger-khan.github.io/hse-check/privacy.html

## Install

| Way | How | Notes |
| --- | --- | --- |
| **Google Play** | Join the test track | In testing. Installs like any other app, with no warnings. |
| **Web app (PWA)** | Host `www/` on any HTTPS site, open it, then **Install app** (Android) or **Share → Add to Home Screen** (iPhone) | Full screen and offline, no APK. See `docs/PUBLISHING.md`, Part A. |
| **APK from GitHub** | **Actions → Build Android app → Run workflow**, then download `HSE-Site-Check-APK` from the run's Artifacts | About 10 minutes. Android warns about an unknown source, as it does for any APK installed outside Play. |
| **App Store** | `npm install`, then `npm run ios` on a Mac with Xcode | See `docs/PUBLISHING.md`, Part C. |

## Development

The whole app is one file, **`src/app.html`**: plain HTML, CSS and JavaScript with no framework.
jsPDF is the only library. Edit that file, then build; never edit `www/index.html` or
`dist/artifact/index.html` by hand, because the build overwrites them.

```bash
npm install          # once: Capacitor and build tools
npm run build        # writes www/index.html (app and PWA) and dist/artifact/index.html (Claude version)
npm run dev          # build, then serve http://localhost:8080
npm test             # 30 browser checks of the full flow
```

`npm test` needs Python once: `pip install playwright pillow`, then `python -m playwright install chromium`.
`CLAUDE.md` describes the code layout, data model and rules for changes.

Every pull request runs the **Test** workflow: it rebuilds the app, fails if `www/` or `dist/` was not
rebuilt, and runs the browser tests. Every push to `main` runs **Build Android app**, which builds the APK
and, when the signing secrets are set, a signed Play bundle.

### Releasing

1. Raise `VERSION` in `src/app.html` and `www/sw.js`, and `version` in `package.json`, together.
2. Add the changes to `CHANGELOG.md`, run `npm run build` and `npm test`.
3. Store apps: `npx cap sync`, raise the Android version code or iOS build number, then build and upload.
   `scripts/build-release.ps1` builds a signed Play bundle on Windows.

The Android package id is `com.yameen.hsecheck`. It cannot change once the app is on Google Play.

## Project layout

| Path | Contents |
| --- | --- |
| `src/app.html` | The source of the app |
| `www/` | Built app: what the APK, iOS app and web install use |
| `dist/artifact/` | Built Claude artifact version |
| `native/` | Capacitor bridge for saving and sharing files, and the Android widget |
| `scripts/` | Build, native patching and release scripts |
| `tests/e2e.py` | End-to-end browser test |
| `docs/` | [User guide](docs/USER_GUIDE.md), [publishing](docs/PUBLISHING.md), [store listing](docs/STORE_LISTING.md), [site types](docs/SITE_TYPES.md), [privacy policy](docs/PRIVACY_POLICY.md), [security](docs/SECURITY.md) |
| `store/` | Play Store icon, feature graphic and screenshots (Android phone and 6.9-inch iPhone) |
| `assets/`, `resources/` | Icon and splash sources, Apple privacy manifest |
| `media/`, `tools/walkthrough/` | Walkthrough video and the scripts that film it |

## Licence

MIT, © 2026 Engr. Imaad Ullah Khan Yameen. See [LICENSE](LICENSE) and
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Contact: yameenimaad@gmail.com
