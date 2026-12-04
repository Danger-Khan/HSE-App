# Author::ImaadUllahKhanYameen
"""End-to-end test of the offline app (www/) in a real Chromium browser.

Walks the whole flow: officer account, wrong password, recovery code, crew with PPE colours,
camera pop-up, roll call with issues, landslide signs, the three PDFs, backup export,
reload (records must persist), themes and screen sizes.

Setup once:   pip install playwright pillow   then   python -m playwright install chromium
              (or set CHROME_PATH to an installed Chrome instead of installing chromium)
Run:          npm test        (or: python tests/e2e.py)
Results:      tests/out/  (screenshots, PDFs, backup). Exit code 1 on any failure.
"""
import http.server, threading, os, sys, mimetypes, urllib.parse, tempfile, time
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
WWW = ROOT / 'www'
OUT = ROOT / 'tests' / 'out'; OUT.mkdir(parents=True, exist_ok=True)

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = urllib.parse.urlparse(self.path).path
        f = WWW / (p.lstrip('/') or 'index.html')
        if not f.is_file(): self.send_response(404); self.end_headers(); return
        ct = 'application/manifest+json' if f.suffix == '.webmanifest' else (mimetypes.guess_type(str(f))[0] or 'application/octet-stream')
        self.send_response(200); self.send_header('Content-Type', ct); self.end_headers(); self.wfile.write(f.read_bytes())

srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/index.html'

def figure(i, w=1500, h=2000):
    cols = [(255, 106, 19), (255, 209, 0), (31, 111, 209), (34, 164, 93)]
    im = Image.new('RGB', (w, h), (90 + i * 20, 110, 130)); d = ImageDraw.Draw(im)
    d.ellipse((w*.3, h*.12, w*.7, h*.42), fill=(222, 184, 150)); d.rectangle((w*.2, h*.42, w*.8, h*.95), fill=cols[i % 4])
    d.pieslice((w*.28, h*.06, w*.72, h*.3), 180, 360, fill=(255, 209, 0))
    f = OUT / f'photo{i}.jpg'; im.save(f, quality=90); return str(f)
P = [figure(i) for i in range(4)]

log, failures = [], []
def check(cond, msg):
    (log if cond else failures).append(('PASS ' if cond else 'FAIL ') + msg)

with sync_playwright() as pw, tempfile.TemporaryDirectory() as prof:
    ctx = pw.chromium.launch_persistent_context(prof, **({'executable_path': os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}), viewport={'width': 390, 'height': 844}, device_scale_factor=2, accept_downloads=True)
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    def shot(n): pg.screenshot(path=str(OUT / f'{n}.png'))
    def download(selector, name):
        with pg.expect_download(timeout=60000) as d:
            pg.click(selector)
        path = OUT / (name or d.value.suggested_filename); d.value.save_as(path); return path
    try:
        pg.goto(URL); pg.wait_for_timeout(800); shot('01_empty')
        # project details
        pg.click('a[href="#reports"]')
        for k, v in [('project', 'Test Project'), ('site', 'Km 14 cut slope'), ('company', 'Test Builders')]:
            pg.fill(f'[data-cfg={k}]', v)
        pg.wait_for_timeout(1300)
        # officer account
        pg.click('#setBtn'); pg.click('[data-set=setpw]')
        pg.fill('.dlgw input[data-i="0"]', 'Test Officer'); pg.fill('.dlgw input[data-i="3"]', 'site1234'); pg.fill('.dlgw input[data-i="4"]', 'site1234')
        pg.click('.dlgw [data-a="1"]'); pg.wait_for_selector('.code-big', timeout=15000)
        code = pg.inner_text('.code-big'); check(len(code) == 14, 'recovery code shown')
        pg.click('.dlgw [data-a="1"]'); pg.click('[data-set=lock]'); pg.click('.sh-head [data-close]')
        # locked: wrong password, then recovery code
        pg.click('a[href="#crew"]'); pg.click('#addCrew')
        pg.fill('.dlgw input[data-i="0"]', 'wrong'); pg.click('.dlgw [data-a="1"]'); pg.wait_for_timeout(1500)
        check('not right' in pg.inner_text('.dlgw .err'), 'wrong password refused')
        pg.fill('.dlgw input[data-i="0"]', code); pg.click('.dlgw [data-a="1"]')
        pg.wait_for_selector('.dlgw [data-a="1"]:has-text("OK")', timeout=15000); pg.click('.dlgw [data-a="1"]')
        pg.fill('.dlgw input[data-i="0"]', 'newpass99'); pg.fill('.dlgw input[data-i="1"]', 'newpass99'); pg.click('.dlgw [data-a="1"]')
        pg.wait_for_selector('.code-big', timeout=15000); pg.click('.dlgw [data-a="1"]'); pg.wait_for_timeout(300)
        check(pg.locator('[data-savecrew]').count() == 1, 'recovery code unlocks and opens the crew form')
        # crew
        people = [('Ali Khan', 'Mason'), ('Bilal Ahmed', 'Site engineer'), ('Gul Zaman', 'Electrician')]
        for i, (n, r) in enumerate(people):
            if pg.locator('[data-savecrew]').count() == 0: pg.click('#addCrew')
            pg.set_input_files('#refCam', P[i]); pg.wait_for_timeout(400)
            pg.fill('[data-cf=name]', n); pg.select_option('[data-cf=role]', r)
            if i == 0: pg.click('[data-col=vest][data-v="Lime yellow"]')
            if i == 2: pg.click('[data-on=goggles]')
            pg.click('[data-savecrew]'); pg.wait_for_timeout(1200)
            if pg.locator('.dlgw').count(): pg.click('.dlgw [data-a="1"]'); pg.wait_for_timeout(300)
        check(pg.locator('#crewList .row').count() == 3, 'three people in the crew list')
        # roll call with camera pop-up
        pg.click('a[href="#today"]'); pg.click('#nextBtn'); pg.click('[data-pick=ckCam]'); pg.wait_for_timeout(200)
        check(pg.locator('.dlgw:has-text("Allow the camera")').count() == 1, 'camera pop-up shown before permission')
        with pg.expect_file_chooser() as fc:
            pg.click('.dlgw [data-a="1"]')
        fc.value.set_files(P[0]); pg.wait_for_timeout(600)
        pg.click('[data-allworn]'); pg.click('[data-saveck="1"]'); pg.wait_for_timeout(900)
        pg.set_input_files('#ckCamG', P[1]); pg.wait_for_timeout(600)
        pg.click('[data-allworn]'); pg.click('.ppe[data-k=helmet] [data-st=missing]'); pg.select_option('[data-action]', 'Replaced on site')
        pg.click('[data-saveck="0"]'); pg.wait_for_timeout(900)
        check(pg.inner_text('#sumBig') == '2 of 3', 'summary shows 2 of 3 checked')
        shot('02_today')
        # landslide
        pg.click('a[href="#site"]'); pg.check('[data-slide=cracks]'); pg.wait_for_timeout(1600)
        check('Stop work' in pg.inner_text('#lvlPanel'), 'critical sign gives Stop work')
        # PDFs and backup
        pg.click('a[href="#reports"]')
        for sel in ['[data-pdf=day]', '[data-pdf=rec]', '[data-pdf=reg]']:
            f = download(sel, None); check(f.stat().st_size > 20000, f'PDF saved: {f.name}')
            pg.wait_for_function("!document.querySelector('[data-pdf=day]').disabled", timeout=60000)
        pg.click('#setBtn')
        b = download('[data-set=export]', 'backup.json'); check(b.stat().st_size > 10000, 'backup exported')
        pg.click('.sh-head [data-close]')
        # persistence
        pg.reload(); pg.wait_for_timeout(1500)
        check(pg.locator('#roll .row').count() == 3 and pg.inner_text('#sumBig') == '2 of 3', 'records survive a reload')
        # themes and sizes
        for sk in ['sun', 'hivis', 'midnight', 'auto']:
            pg.click('#setBtn'); pg.click(f'[data-skin-set={sk}]'); pg.click('.sh-head [data-close]'); shot(f'theme_{sk}')
        for w, h in [(320, 640), (768, 1024), (1280, 860)]:
            pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(300); shot(f'size_{w}')
            check(pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'), f'no sideways scroll at {w}px')
    except Exception as e:
        failures.append('FAIL exception: ' + str(e)[:500]); shot('fail')
    check(not errors, 'no JavaScript errors' + (': ' + '; '.join(errors[:3]) if errors else ''))
    ctx.close()

print('\n'.join(log + failures))
print(f'\n{len(log)} passed, {len(failures)} failed. Output in {OUT}')
sys.exit(1 if failures else 0)
