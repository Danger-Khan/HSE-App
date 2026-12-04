# Author::ImaadUllahKhanYameen
"""Films the walkthrough video from the real app (www/). One MP4 per scene, then joins them.
Needs: pip install playwright pillow  +  python -m playwright install chromium  +  ffmpeg on PATH.
Optional: pdftoppm (poppler) to show the PDF pages in step 8.  Run: python tools/walkthrough/film.py
Output: media/HSE_Site_Check_Walkthrough.mp4 (scenes kept in tools/walkthrough/scenes/)."""
import http.server, threading, os, sys, json, base64, subprocess, time, shutil, urllib.parse, mimetypes
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[2]
ROOT = str(REPO); OUT = str(REPO / 'tools/walkthrough/out'); SC = str(REPO / 'tools/walkthrough/scenes')
STOP_AFTER = int(sys.argv[1]) if len(sys.argv) > 1 else 99
os.makedirs(OUT, exist_ok=True); os.makedirs(SC, exist_ok=True)
def figure(i, w=1500, h=2000):
    cols = [(255, 106, 19), (255, 209, 0), (31, 111, 209), (34, 164, 93)]
    im = Image.new('RGB', (w, h), (90 + i * 20, 110, 130)); d = ImageDraw.Draw(im)
    d.ellipse((w*.3, h*.12, w*.7, h*.42), fill=(222, 184, 150)); d.rectangle((w*.2, h*.42, w*.8, h*.95), fill=cols[i % 4])
    d.rectangle((w*.2, h*.6, w*.8, h*.64), fill=(220, 220, 220)); d.pieslice((w*.28, h*.06, w*.72, h*.3), 180, 360, fill=(255, 255, 255) if i else (255, 209, 0))
    f = os.path.join(OUT, f'p{i}.jpg'); im.save(f, quality=90); return f
P = [figure(i) for i in range(5)]

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = urllib.parse.urlparse(self.path).path
        f = os.path.join(ROOT, p.lstrip('/'))
        if os.path.isdir(f): f = os.path.join(f, 'index.html')
        if not os.path.isfile(f): self.send_response(404); self.end_headers(); return
        ct = 'application/manifest+json' if f.endswith('.webmanifest') else (mimetypes.guess_type(f)[0] or 'application/octet-stream')
        self.send_response(200); self.send_header('Content-Type', ct); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(open(f, 'rb').read())
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}'
TOTAL = 9
FAST = [False]

with sync_playwright() as pw:
    b = pw.chromium.launch(**({'executable_path': os.environ['CHROME_PATH']} if os.environ.get('CHROME_PATH') else {}), args=['--no-sandbox', '--hide-scrollbars', '--force-color-profile=srgb'])
    ctx = b.new_context(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1, accept_downloads=True, color_scheme='light')
    ctx.add_init_script("try{localStorage.setItem('hse.persist','1')}catch(e){}")
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(BASE + '/tools/walkthrough/stage.html'); pg.wait_for_timeout(2500)
    fr = next(f for f in pg.frames if f.url.endswith('/www/index.html'))
    cdp = ctx.new_cdp_session(pg)
    frames = []; rec = [False]
    def onf(p):
        if rec[0]: frames.append((p['metadata']['timestamp'], p['data']))
        try: cdp.send('Page.screencastFrameAck', {'sessionId': p['sessionId']})
        except Exception: pass
    cdp.on('Page.screencastFrame', onf)
    cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 1080, 'maxHeight': 1920, 'everyNthFrame': 1})

    def start():
        frames.clear()
        frames.append((time.time(), base64.b64encode(pg.screenshot(type='jpeg', quality=92)).decode()))
        rec[0] = True
    def stop(name, hold=0.4):
        pg.wait_for_timeout(150); rec[0] = False; end = time.time()
        d = os.path.join(SC, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        fs = sorted(frames, key=lambda x: x[0]); lines = []
        for i, (ts, data) in enumerate(fs):
            fn = f'f{i:05d}.jpg'; open(os.path.join(d, fn), 'wb').write(base64.b64decode(data))
            nxt = fs[i + 1][0] if i + 1 < len(fs) else end + hold
            lines.append(f"file '{fn}'\nduration {max(nxt - ts, 0.001):.4f}")
        lines.append(f"file 'f{len(fs) - 1:05d}.jpg'")
        open(os.path.join(d, 'list.txt'), 'w').write('\n'.join(lines) + '\n')
        tmp = os.path.join(SC, name + '.tmp.mp4')
        r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(d, 'list.txt'),
                            '-vf', 'fps=30,scale=1080:1920:flags=lanczos,format=yuv420p', '-c:v', 'libx264', '-crf', '21', '-preset', 'veryfast',
                            '-r', '30', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp])
        if r.returncode == 0: os.replace(tmp, os.path.join(SC, name + '.mp4'))
        print(name, len(fs), 'frames', round(end - fs[0][0] + hold, 1), 's', 'ok' if r.returncode == 0 else 'FAIL', flush=True)
    def W(ms): pg.wait_for_timeout(int(ms * (0.15 if FAST[0] else 1)))
    def ifr_origin(): return pg.evaluate("(()=>{const b=document.getElementById('app').getBoundingClientRect();return [b.x,b.y]})()")
    def visible(loc):
        r = loc.evaluate("e=>{const b=e.getBoundingClientRect();return [b.top,b.bottom]}")
        if r[0] < 80 or r[1] > 844 - 80:
            loc.evaluate("e=>e.scrollIntoView({behavior:'smooth',block:'center'})"); W(650)
    def point(loc):
        r = loc.evaluate("e=>{const b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]}"); o = ifr_origin()
        return r, (o[0] + r[0] * 1.659, o[1] + r[1] * 1.659)
    def ripple(loc):
        if FAST[0]: return
        _, (x, y) = point(loc); pg.evaluate(f"tap({x},{y})")
    def press(loc):
        r, (x, y) = point(loc)
        hit = loc.evaluate("(e,p)=>{const h=document.elementFromPoint(p[0],p[1]);return !!h&&(h===e||e.contains(h)||h.contains(e))}", r)
        if hit: pg.mouse.click(x, y)
        else: loc.dispatch_event('click')
    def tap(sel, wait=550, pre=200):
        loc = fr.locator(sel).first; loc.wait_for(state='visible', timeout=15000); visible(loc); ripple(loc); W(pre); press(loc); W(wait)
    def typ(sel, text, delay=55, after=250):
        loc = fr.locator(sel).first; loc.wait_for(state='visible', timeout=15000); visible(loc); ripple(loc); W(150); press(loc)
        if FAST[0]: loc.fill(text)
        else: pg.keyboard.type(text, delay=delay)
        W(after)
    def sel(selector, value, wait=500):
        loc = fr.locator(selector).first; visible(loc); ripple(loc); W(250); loc.select_option(value); W(wait)
    def top(): fr.evaluate("window.scrollTo({top:0,behavior:'smooth'})"); W(700)
    def cap(n, t, s): pg.evaluate(f"cap({n},{TOTAL},{json.dumps(t)},{json.dumps(s)})")
    def photo(input_id, path):
        fr.locator('#' + input_id).set_input_files(path); W(900)
    def camera(path):
        with pg.expect_file_chooser() as fc:
            tap('[data-pick=ckCam]', wait=100)
        fc.value.set_files(path); W(1000)

    # ---------- intro ----------
    pg.evaluate("hideCap()")
    start()
    pg.evaluate("document.getElementById('intro').style.transition='none';card('intro',true)")
    W(3200)
    pg.evaluate("document.getElementById('intro').style.transition='';card('intro',false)")
    cap(1, 'Create the HSE officer account', 'The officer is the admin. Only they can change the crew.')
    W(900); stop('s00_intro', 0)

    # ---------- 1 officer account ----------
    start(); W(1400)
    tap('#setBtn', 900)
    tap('[data-set=setpw]', 700)
    typ('.dlgw input[data-i="0"]', 'Engr. Imaad')
    typ('.dlgw input[data-i="2"]', 'HSE-001')
    typ('.dlgw input[data-i="3"]', 'site1234', 70)
    typ('.dlgw input[data-i="4"]', 'site1234', 70, 400)
    tap('.dlgw [data-a="1"]', 300)
    fr.wait_for_selector('.code-big', timeout=15000); W(2400)
    tap('.dlgw [data-a="1"]', 600)
    tap('.sh-head [data-close]', 700)
    stop('s01_officer')
    if STOP_AFTER <= 1: pg.screenshot(path=OUT + '/check1.jpg', type='jpeg', quality=90); b.close(); print(errs); sys.exit()

    # ---------- 2 project details ----------
    cap(2, 'Add the project details', 'Your project and site name go on every PDF.')
    start(); W(1300)
    tap('a[href="#reports"]', 700)
    typ('[data-cfg=project]', 'Swat Expressway Phase II', 45)
    typ('[data-cfg=site]', 'Km 14 cut slope', 50)
    typ('[data-cfg=company]', 'Khyber Builders', 50, 1400)
    stop('s02_project')

    # ---------- 3 add worker ----------
    cap(3, 'Add each worker and their PPE', 'Pick the colour of every item you issued.')
    start(); W(1300)
    tap('a[href="#crew"]', 700)
    tap('#addCrew', 900)
    photo('refCamG', P[0])
    typ('[data-cf=name]', 'Ali Khan', 70)
    sel('[data-cf=role]', 'Mason')
    typ('[data-cf=idno]', 'EMP-014', 60)
    tap('.ppeblk[data-k=helmet] [data-v="Yellow"]', 500)
    tap('[data-col=vest][data-v="Lime yellow"]', 700)
    typ('[data-ps=shoes][data-p=size]', '42', 90, 500)
    tap('[data-col=ear][data-v="Orange"]', 600)
    tap('[data-savecrew]', 1500)
    stop('s03_worker')
    if STOP_AFTER <= 3: pg.screenshot(path=OUT + '/check3.jpg', type='jpeg', quality=90); b.close(); print(errs); sys.exit()

    # off camera: three more people
    FAST[0] = True
    for (n, r, i, ph, gog) in [('Bilal Ahmed', 'Site engineer', 'EMP-002', P[1], True), ('Gul Zaman', 'Electrician', 'EMP-031', P[2], False), ('Sher Afzal', 'HSE officer', 'EMP-007', P[3], True)]:
        tap('#addCrew'); photo('refCamG', ph); typ('[data-cf=name]', n); sel('[data-cf=role]', r); typ('[data-cf=idno]', i)
        if not gog: tap('[data-on=goggles]')
        tap('[data-savecrew]'); pg.wait_for_timeout(500)
    fr.evaluate("window.scrollTo(0,0)"); FAST[0] = False

    # ---------- 4 roll call ----------
    cap(4, 'Start the morning roll call', 'Take a photo of each worker. It is stamped with name and time.')
    start(); W(1600)
    tap('a[href="#today"]', 1300)
    tap('#nextBtn', 1000)
    tap('[data-pick=ckCam]', 1700)
    with pg.expect_file_chooser() as fc:
        tap('.dlgw [data-a="1"]', wait=100)
    fc.value.set_files(P[0]); W(1300)
    tap('[data-allworn]', 900)
    tap('[data-saveck="1"]', 1100)
    stop('s04_rollcall')

    # ---------- 5 issues ----------
    cap(5, 'Mark anything missing or damaged', 'Then choose the action you took.')
    start(); W(1200)
    camera(P[1])
    tap('[data-allworn]', 600)
    tap('.ppe[data-k=helmet] [data-st=missing]', 600)
    tap('.ppe[data-k=vest] [data-st=damaged]', 700)
    sel('[data-action]', 'Replaced on site', 900)
    tap('[data-saveck="0"]', 1300)
    stop('s05_issues')

    # off camera: third person
    FAST[0] = True
    tap('#nextBtn'); photo('ckCamG', P[2]); tap('[data-allworn]'); tap('[data-saveck="0"]'); pg.wait_for_timeout(600)
    fr.evaluate("window.scrollTo(0,0)"); FAST[0] = False

    # ---------- 6 overview ----------
    cap(6, 'See the whole crew at a glance', 'Green ring: worn. Red: missing. Yellow: damaged.')
    start(); W(2600)
    tap('#filter [data-f=bad]', 1600)
    tap('#filter [data-f=all]', 1400)
    stop('s06_overview')

    # ---------- 7 landslide ----------
    cap(7, 'Watch the slope every day', 'Tick the warning signs you see. The app suggests a level.')
    start(); W(1400)
    tap('a[href="#site"]', 1300)
    tap('[data-slide=seep]', 300); top(); W(1300)
    tap('[data-slide=cracks]', 300); top(); W(2200)
    stop('s07_landslide')

    # ---------- 8 PDF ----------
    cap(8, 'Download the daily PDF', 'Photos, PPE colours, site conditions and signature lines.')
    start(); W(1300)
    tap('a[href="#reports"]', 900)
    with pg.expect_download(timeout=60000) as d:
        tap('[data-pdf=day]', 200)
    d.value.save_as(OUT + '/day.pdf')
    has_pdf = shutil.which('pdftoppm') is not None
    if has_pdf: subprocess.run(['pdftoppm', '-r', '110', '-png', '-f', '1', '-l', '2', OUT + '/day.pdf', OUT + '/day'])
    W(900)
    if has_pdf:
        pg.evaluate("pdf('pdf1','/tools/walkthrough/out/day-1.png',true)"); W(2800)
        pg.evaluate("pdf('pdf2','/tools/walkthrough/out/day-2.png',true)"); W(2800)
        pg.evaluate("pdf('pdf1',null,false);pdf('pdf2',null,false)"); W(700)
    else: W(2500)
    stop('s08_pdf')

    # ---------- 9 themes ----------
    cap(9, 'Pick a theme for the site', 'Sunlight for bright sun. Hi-vis for low light.')
    start(); W(1300)
    tap('a[href="#today"]', 800)
    tap('#setBtn', 900)
    tap('[data-skin-set=sun]', 1300)
    tap('[data-skin-set=hivis]', 1300)
    tap('.sh-head [data-close]', 2000)
    stop('s09_themes')

    # ---------- outro ----------
    start()
    pg.evaluate("card('outro',true)"); W(4600)
    stop('s10_outro', 0.3)
    print('errors:', errs)
    b.close()

# ---------- join the scenes ----------
names = sorted(f for f in os.listdir(SC) if f.startswith('s') and f.endswith('.mp4') and 'tmp' not in f)
open(os.path.join(SC, 'all.txt'), 'w').write(''.join(f"file '{n}'\n" for n in names))
final = REPO / 'media' / 'HSE_Site_Check_Walkthrough.mp4'; final.parent.mkdir(exist_ok=True)
tmp = str(final) + '.tmp.mp4'
r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(SC, 'all.txt'), '-c', 'copy', '-movflags', '+faststart', tmp])
if r.returncode == 0: os.replace(tmp, final); print('Saved', final)
