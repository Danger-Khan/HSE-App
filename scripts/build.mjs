// Author::ImaadUllahKhanYameen
// Builds the app from the single source file src/app.html.
//   www/index.html            -> offline app (APK / iOS / PWA): local fonts and jsPDF, service worker, Capacitor bridge
//   dist/artifact/index.html  -> Claude artifact version: Google Fonts and jsPDF from cdnjs, Claude storage
// Usage: npm run build   (or: node scripts/build.mjs)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const src = fs.readFileSync(path.join(root, 'src', 'app.html'), 'utf8');

const ART_ASSETS = [
  '<link rel="preconnect" href="https://fonts.googleapis.com">',
  '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
  '<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Barlow+Semi+Condensed:wght@600;700&display=swap" rel="stylesheet">'
].join('\n');
const APP_ASSETS = [
  '<meta name="theme-color" content="#0b4f96">',
  '<meta name="description" content="Daily PPE roll call with photos, landslide watch and PDF reports for construction sites.">',
  '<meta name="apple-mobile-web-app-capable" content="yes">',
  '<meta name="apple-mobile-web-app-title" content="HSE Check">',
  '<meta name="mobile-web-app-capable" content="yes">',
  '<link rel="manifest" href="manifest.webmanifest">',
  '<link rel="icon" href="icons/icon-192.png">',
  '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">',
  '<link rel="stylesheet" href="fonts/fonts.css">',
  '<script src="vendor/native.js"></script>'
].join('\n');

function build(target, assets, pdfLib, viewportExtra) {
  const out = src
    .replaceAll('%%ASSETS%%', assets)
    .replaceAll('%%PDF_LIB%%', pdfLib)
    .replaceAll('%%TARGET%%', target)
    .replaceAll('%%VIEWPORT_EXTRA%%', viewportExtra);
  const left = out.match(/%%[A-Z_]+%%/g);
  if (left) throw new Error('Unfilled placeholders: ' + left.join(', '));
  return out;
}

const app = build('app', APP_ASSETS, 'vendor/jspdf.umd.min.js', ', viewport-fit=cover');
const art = build('artifact', ART_ASSETS, 'https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js', '');
fs.writeFileSync(path.join(root, 'www', 'index.html'), app);
fs.mkdirSync(path.join(root, 'dist', 'artifact'), { recursive: true });
fs.writeFileSync(path.join(root, 'dist', 'artifact', 'index.html'), art);
console.log(`Built www/index.html (${app.length} bytes) and dist/artifact/index.html (${art.length} bytes)`);
