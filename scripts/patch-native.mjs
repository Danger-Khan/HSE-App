// Author::ImaadUllahKhanYameen
// Adds the camera permission and its explanation text to the native projects.
// Run after `npx cap add android` / `npx cap add ios` (the npm scripts do this for you).
// Safe to run more than once.
import fs from 'node:fs';

const CAMERA_TEXT = 'HSE Check uses the camera to photograph workers wearing their PPE and site conditions for your daily HSE records.';
const PHOTOS_TEXT = 'HSE Check lets you pick an existing photo of a worker or the site from your library.';
let changed = 0;

// ---------- Android ----------
const manifest = 'android/app/src/main/AndroidManifest.xml';
if (fs.existsSync(manifest)) {
  let xml = fs.readFileSync(manifest, 'utf8');
  const add = [
    '<uses-permission android:name="android.permission.CAMERA" />',
    '<uses-feature android:name="android.hardware.camera" android:required="false" />'
  ].filter(line => !xml.includes(line.split(' ')[1]));
  if (add.length) {
    xml = xml.replace(/(<manifest[^>]*>)/, `$1\n    ${add.join('\n    ')}`);
    fs.writeFileSync(manifest, xml);
    changed++;
    console.log('Android: camera permission added');
  } else console.log('Android: already patched');
}

// ---------- Android home-screen widget ----------
const main = 'android/app/src/main/';
if (fs.existsSync(manifest)) {
  const java = main + 'java/com/yameen/hsecheck/';
  const from = name => fs.readFileSync('native/widget/' + name, 'utf8').replace(/\r/g, '').replaceAll('PACKAGE', 'com.yameen.hsecheck');
  for (const dir of ['res/layout', 'res/xml']) fs.mkdirSync(main + dir, { recursive: true });
  fs.writeFileSync(java + 'InfoWidget.java', from('InfoWidget.java'));
  fs.writeFileSync(java + 'WidgetsPlugin.java', from('WidgetsPlugin.java'));
  fs.writeFileSync(main + 'res/layout/widget_info.xml', from('widget_info.xml'));
  fs.writeFileSync(main + 'res/xml/widget_provider.xml', from('widget_provider.xml'));
  fs.writeFileSync(java + 'MainActivity.java', `// Author::ImaadUllahKhanYameen
package com.yameen.hsecheck;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(WidgetsPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
`);
  const xml = fs.readFileSync(manifest, 'utf8');
  if (!xml.includes('.InfoWidget')) fs.writeFileSync(manifest, xml.replace(/( *)<\/application>/, (end) => from('receiver.xml') + end));
  const strings = main + 'res/values/strings.xml';
  const s = fs.readFileSync(strings, 'utf8');
  if (!s.includes('widget_about')) fs.writeFileSync(strings, s.replace('</resources>', '    <string name="widget_about">Roll call today</string>\n    <string name="widget_empty">Open HSE Check to fill this in.</string>\n</resources>'));
  console.log('Android: home-screen widget added');
}

// ---------- Android version, taken from package.json ----------
const gradle = 'android/app/build.gradle';
if (fs.existsSync(gradle)) {
  const v = JSON.parse(fs.readFileSync('package.json', 'utf8')).version;
  const [major, minor, patch] = v.split('.').map(Number);
  const name = patch ? v : `${major}.${minor}`;
  const code = major * 10000 + minor * 100 + patch;
  const g = fs.readFileSync(gradle, 'utf8')
    .replace(/versionCode \d+/, `versionCode ${code}`)
    .replace(/versionName "[^"]*"/, `versionName "${name}"`);
  fs.writeFileSync(gradle, g);
  console.log(`Android: version ${name} (code ${code})`);
}

// ---------- Android release signing, from key.properties in the project folder (git-ignored) ----------
if (fs.existsSync(gradle)) {
  const g = fs.readFileSync(gradle, 'utf8');
  if (!g.includes('// hse-signing')) {
    fs.appendFileSync(gradle, `
// hse-signing (added by scripts/patch-native.mjs)
def hseKeyFile = rootProject.file('../key.properties')
if (hseKeyFile.exists()) {
    def hseKeys = new Properties()
    hseKeyFile.withInputStream { hseKeys.load(it) }
    android {
        signingConfigs {
            upload {
                storeFile file(hseKeys['storeFile'])
                storePassword hseKeys['storePassword']
                keyAlias hseKeys['keyAlias']
                keyPassword hseKeys['keyPassword']
            }
        }
        buildTypes { release { signingConfig signingConfigs.upload } }
    }
}
`);
    console.log('Android: release signing added');
  }
}

// ---------- iOS ----------
const plist = 'ios/App/App/Info.plist';
if (fs.existsSync(plist)) {
  let p = fs.readFileSync(plist, 'utf8');
  const keys = {
    NSCameraUsageDescription: `<string>${CAMERA_TEXT}</string>`,
    NSPhotoLibraryUsageDescription: `<string>${PHOTOS_TEXT}</string>`,
    UIFileSharingEnabled: '<true/>',
    LSSupportsOpeningDocumentsInPlace: '<true/>',
    ITSAppUsesNonExemptEncryption: '<false/>'
  };
  let add = '';
  for (const [k, v] of Object.entries(keys)) if (!p.includes(`<key>${k}</key>`)) add += `\t<key>${k}</key>\n\t${v}\n`;
  if (add) {
    p = p.replace(/<dict>/, `<dict>\n${add}`);
    fs.writeFileSync(plist, p);
    changed++;
    console.log('iOS: camera, photo library and Files app keys added');
  } else console.log('iOS: already patched');
  const priv = 'ios/App/App/PrivacyInfo.xcprivacy';
  if (!fs.existsSync(priv)) {
    fs.copyFileSync('resources/ios/PrivacyInfo.xcprivacy', priv);
    console.log('iOS: PrivacyInfo.xcprivacy copied. In Xcode, drag it into the App group so it joins the App target.');
  }
}

if (!fs.existsSync(manifest) && !fs.existsSync(plist)) console.log('No native projects yet. Run `npx cap add android` or `npx cap add ios` first.');
