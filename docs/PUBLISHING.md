# Publishing HSE Check

Fees and rules below were checked in November 2026. Stores change them, so confirm on the linked pages before you pay.

---

## Part A: web install (PWA), free, about 10 minutes

The `www` folder is the whole app. Host it on any HTTPS address.

**GitHub Pages**
1. Create a free GitHub account and a new public repository called `hse-site-check`.
2. Upload the *contents* of `www` (so `index.html` is at the top level).
3. Go to **Settings → Pages**, choose **Deploy from a branch**, pick `main` and `/ (root)`, then **Save**.
4. After a minute, the app is live at `https://YOUR-NAME.github.io/hse-site-check/`, and the privacy policy is at `…/privacy.html`.

**Netlify Drop:** go to app.netlify.com/drop and drag the `www` folder in.

**Install on phones**
- Android: open the link in Chrome and tap **Install app**, or open the menu and choose **Add to Home screen**.
- iPhone: open the link in Safari, tap **Share**, then **Add to Home Screen**.

The app then opens full screen and works offline. There is no APK, no Play Protect scan and no store review.

---

## Part B: Google Play (Android)

### What you need
- A computer with **Node.js 20 or newer** and **Android Studio**.
- A **Google Play Console** account. The registration fee is a one-time US$25, and Google may ask for ID that matches your card.
- **Personal accounts created after 13 November 2023** must run a **closed test with at least 12 testers, opted in for 14 days in a row**, before applying for production. Organisation accounts (which need a D-U-N-S number) don't have this rule. Start recruiting testers early.

### Build
```bash
npm install
npm run android      # adds the Android project, camera permission and icons, then opens Android Studio
```
In Android Studio:
1. Plug in a phone with USB debugging on, press **Run ▶** and test the camera, PDFs and backup.
2. Go to **Build → Generate Signed App Bundle / APK → Android App Bundle**.
3. Create an **upload key** (keystore). **Back up the keystore file and both passwords.** If you lose them, you can't update the app.
4. Build the **release** bundle. It is written to `android/app/release/app-release.aab`.

### Signed bundle from the command line (this PC)
1. Create the upload key once. Type the password yourself:
   `powershell -ExecutionPolicy Bypass -File D:\Yameen\Apps	ools\scripts\make_upload_key.ps1 -KeyFile D:\Yameen\Keys\hse-upload.jks -PropertiesFile D:\Yameen\Apps\HSESiteCheck\key.properties`
2. Build: `powershell -ExecutionPolicy Bypass -File scriptsuild-release.ps1`
3. Upload `apk\HSE-Check-<version>.aab`.

### Play Console
1. **Create app.** Name: HSE Check. Default language: English. Type: App. Price: Free.
2. **Store listing:** copy the texts from `STORE_LISTING.md`. Upload `store/icon-512-play.png`, `store/feature-graphic-1024x500.png` and the `store/screenshots/android-phone-*.png` files.
3. **App content:**
   - Privacy policy: your `privacy.html` link from Part A.
   - Ads: No.
   - App access: all features available without special access. The officer account is created inside the app.
   - Content rating: fill in the questionnaire (a business utility with no violence, gambling or user chat). It normally rates for everyone.
   - Target audience: **18 and over** (a workplace tool).
   - Data safety: see the answers in `STORE_LISTING.md`.
   - Government app, financial features, health: No.
4. **Testing → Closed testing:** upload the `.aab`, add your testers' emails and send them the opt-in link. Keep at least 12 opted in for 14 days.
5. **Apply for production** from the Dashboard, then roll out the release.

For your own company phones before release, use **Internal testing**: it installs from Play with no warnings.

---

## Part C: Apple App Store (iPhone and iPad)

### What you need
- A **Mac with Xcode** (current version).
- **Apple Developer Program** membership: US$99 per year (or the local price). Fee waivers exist for eligible non-profits, schools and government bodies.

### Build
```bash
npm install
npm run ios          # adds the iOS project, camera text and icons, then opens Xcode
```
In Xcode:
1. Drag `ios/App/App/PrivacyInfo.xcprivacy` into the **App** group and tick the App target.
2. **Signing & Capabilities:** choose your Team. The Bundle Identifier is the `appId` from `capacitor.config.json`.
3. Run on an iPhone and test the camera, the PDF share sheet and backup.
4. Go to **Product → Archive → Distribute App → App Store Connect → Upload**.

### App Store Connect
1. **New app.** Platform iOS. Name: HSE Check. Primary category: Business.
2. Copy the subtitle, description, keywords and support details from `STORE_LISTING.md`. Upload the `store/screenshots/iphone-6.9in-*.png` files.
3. **App Privacy:** choose **Data Not Collected**. Privacy policy URL: your `privacy.html` link.
4. **Export compliance:** the app uses only standard password hashing. `ITSAppUsesNonExemptEncryption` is already set to NO.
5. **Age rating:** answer No to every content question, which gives 4+.
6. Test with **TestFlight**, then **Submit for Review**.

---

## Updating a published app
1. Edit `www/`. Raise `VERSION` in `www/sw.js` and `version` in `package.json`.
2. Run `npx cap sync`.
3. Android: raise `versionCode` and `versionName` in `android/app/build.gradle`, then build a new signed bundle and upload it.
4. iOS: raise Version and Build in Xcode, then Archive and upload.
