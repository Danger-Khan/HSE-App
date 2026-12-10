// Author::ImaadUllahKhanYameen
// Native bridge for the installed Android / iOS app (Capacitor).
// Bundled to www/vendor/native.js with: npm run build:native
import { Capacitor, registerPlugin } from '@capacitor/core';
import { Filesystem, Directory } from '@capacitor/filesystem';
import { Share } from '@capacitor/share';

function toBase64(blob) {
  return new Promise((resolve, reject) => {
    const r = new FileReader();
    r.onload = () => resolve(String(r.result).split(',')[1] || '');
    r.onerror = reject;
    r.readAsDataURL(blob);
  });
}

const widgets = registerPlugin('Widgets'); // Android home-screen widget, added by scripts/patch-native.mjs
const android = Capacitor.getPlatform() === 'android';

window.HSENative = {
  widget(data) { if (android) widgets.update({ data }).catch(() => {}); },
  pinWidget: () => widgets.pin({}).then(r => r.asked, () => false),
  isNative: Capacitor.isNativePlatform(),
  platform: Capacitor.getPlatform(),
  // Writes a PDF or backup, then opens the share sheet so the user can
  // save it to Files / Drive or send it on WhatsApp or email.
  async saveFile(name, blob) {
    const ios = Capacitor.getPlatform() === 'ios';
    const res = await Filesystem.writeFile({
      path: 'HSE-Check/' + name,
      data: await toBase64(blob),
      directory: ios ? Directory.Documents : Directory.Cache,
      recursive: true
    });
    try {
      await Share.share({ title: name, files: [res.uri], dialogTitle: 'Save or send ' + name });
    } catch (e) {
      if (!/cancel/i.test(String(e && e.message))) throw e;
    }
    return res.uri;
  }
};
