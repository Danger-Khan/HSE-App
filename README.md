# HSE Site Check

A daily PPE roll call and site-safety app for construction and landslide-prone sites.

- **Crew register.** Each person's details and the PPE issued to them, with its colour: helmet, hi-vis coat, goggles, safety shoes and earplugs.
- **Daily photo check.** Photograph each worker, then mark each item Worn, Missing or Damaged and record whether they are fit for work. Photos are compressed and stamped with the person's name, date and time.
- **Landslide watch.** Weather, nine warning signs and a suggested level (Normal, Watch or Stop work), plus ten site controls, incidents, notes and site photos.
- **PDF reports.** A daily report, one person's full record, and a crew and PPE register. A Copy summary button gives a WhatsApp-ready text version.
- **HSE officer account.** The officer is the admin. Only they can change the crew, PPE issue and project details, clear checks or make backups. Supervisors can still do daily checks.
- **Works offline.** Records stay on the device. You can move them to a new phone with a backup file, photos included.
- **Six themes and any screen size,** from a 320 px phone up to a desktop.

Version 1.1.0 · MIT Licence · © 2026 Engr. Imaad Ullah Khan Yameen

---

## What's in this folder

| Path | What it is |
|---|---|
| `www/` | The complete app. It is static files only: open it from any web server and it works offline after the first load. |
| `www/privacy.html` | The privacy policy page that app stores ask you to link to. |
| `capacitor.config.json`, `package.json` | Settings for building the Android and iOS apps with Capacitor 8. |
| `native/native.js` | A small bridge that saves PDFs and opens the share sheet inside the installed app. It is already built into `www/vendor/native.js`. |
| `scripts/patch-native.mjs` | Adds the camera permission and its explanation text to the Android and iOS projects. |
| `assets/` | The icon and splash images. `npm run icons` turns these into every size each store needs. |
| `resources/ios/PrivacyInfo.xcprivacy` | Apple's privacy manifest: no tracking, no data collected. |
| `store/` | Play Store icon, feature graphic, and screenshots sized for Android phones (1080×1920) and the 6.9-inch iPhone (1320×2868). |
| `docs/` | User guide, publishing guide, store listing text, privacy policy and security notes. |
| `LICENSE`, `THIRD_PARTY_NOTICES.md` | Your MIT licence and the licences of the open-source parts used. |

## Three ways to install

**1. Quickest, no store and no security warnings: install from the web (PWA).**
Put the `www` folder on any HTTPS host. GitHub Pages and Netlify Drop are both free. Then:
- **Android (Chrome):** open the link and tap **Install app**, or go to Settings → Install the app on this device.
- **iPhone (Safari):** tap **Share**, then **Add to Home Screen**.

This gives a home-screen app that runs full screen and offline, with no APK and no Play Protect scan. The full steps are in `docs/PUBLISHING.md` → Part A.

**APK without Android Studio: let GitHub build it.** Upload this whole folder to a GitHub repository (a private one is fine). Then open **Actions → Build Android app → Run workflow**. After about 10 minutes, download `HSE-Site-Check-debug.apk` from the run's **Artifacts**, copy it to the phone and install it. Android will warn about an app from an unknown source; that's normal for any APK installed outside Play. The workflow is `.github/workflows/build-android.yml`.

**2. Google Play (Android).** Run `npm install`, then `npm run android`, then build a signed bundle in Android Studio. See `docs/PUBLISHING.md` → Part B.

**3. Apple App Store (iPhone / iPad).** You need a Mac with Xcode. Run `npm install`, then `npm run ios`. See `docs/PUBLISHING.md` → Part C.

> **Why does Android warn when I install an APK?** Any APK installed from outside Google Play triggers a Play Protect check and an "unknown sources" warning, however safe it is. To avoid that, publish on Google Play: an internal or closed test track installs like any normal app. Or use the web install in option 1.

## Try it on your computer

```bash
npm run serve        # then open http://localhost:8080
```

## Before you publish, change these

- `capacitor.config.json` → `appId`. It must be unique to you, for example `com.yourcompany.hsesitecheck`, and it can't be changed after the first store upload.
- The contact email in `docs/PRIVACY_POLICY.md` and `www/privacy.html`, if you want a different one.
- The store screenshots use sample people drawn as figures. You can keep them, or retake them with real crew who have agreed to it.

## Updating the app later

1. Change the app in `www/`. Raise `VERSION` in `www/sw.js` and `version` in `package.json`.
2. Web install: upload the new `www`. Phones update the next time they open the app online.
3. Store apps: run `npx cap sync`, raise the version code (Android) or build number (iOS), then build and upload again.

## Licence

MIT: free to use, change, publish and sell, including through app stores. See `LICENSE` and `THIRD_PARTY_NOTICES.md`.
