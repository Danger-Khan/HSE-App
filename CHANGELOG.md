# Changelog

## 1.2.0 · 7 Dec 2026
- **First screen** while there is no HSE officer account: create it, restore from a backup, back up existing records, or skip
- Optional photo on the HSE officer account
- Android home-screen widget: people checked today, PPE issues and slope level (no names)
- **Site type** section on the Site tab: building, road, excavation, cliff, mountain, riverside, water, flat ground and tunnel, each with its own checks, included in the daily PDF and text summary
- Android package id is now `com.yameen.hsecheck`. Android treats it as a new app: move records with a backup.
- The app is now called **HSE Check**. Package id, saved data and old backup files are unaffected; saved files go to an `HSE-Check` folder.
- Signed Play bundle can be built with `scripts/build-release.ps1`.

## 1.1.0 · 29 Nov 2026
- HSE officer account (admin) with recovery code and automatic sign-out
- Camera explanation pop-up before the phone's permission request
- Six themes, and layouts for phones, tablets and desktops
- Offline web app (PWA) and Capacitor projects for Google Play and the App Store
- Backup export and import, photos included

## 1.0.0
- Crew register with PPE colours, daily photo checks, landslide watch, PDF reports
