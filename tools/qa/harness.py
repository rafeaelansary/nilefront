"""Start the game in headless Chrome on the real GPU: the closure hook (window.__g evaluates inside the game's
IIFE), a pointer-lock shim, and a virtual clock (window.__step(ms) advances the game by exactly ms)."""
import sys, os, json, time, base64, subprocess, tempfile, shutil, signal, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'portal', 'video'))
import record as R
ANCHOR = "  startBtn.disabled = false;\n  refreshTitle();\n"
DEFAULT_SRC = os.path.join(ROOT, 'tools', 'portal', 'build', 'index.html')
SEED = ("(()=>{ let a = 0x9e3779b9; Math.random = function(){ a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);"
        " t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })();")
PHONE_UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'

TRACE_JS = ("<script>(function(){ window.__meshSrc = new WeakMap(); const add0 = THREE.Object3D.prototype.add;"
            " THREE.Object3D.prototype.add = function(){ for(let i=0;i<arguments.length;i++){ const o = arguments[i];"
            " if(o && o.isMesh && !__meshSrc.has(o)){ const s = (new Error().stack || '').split('\\n'); __meshSrc.set(o, s.slice(2, 5).map(l => l.trim()).join(' < ')); } }"
            " return add0.apply(this, arguments); }; })();</script>")
# Lines of the served page (a build) mapped back to the repo's index.html by their text.
def src_lines(stack, site):
    import re
    served = open(os.path.join(site, 'index.html'), encoding='utf-8').read().split('\n')
    repo = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read().split('\n')
    out = []
    for m in re.finditer(r'index\.html:(\d+):\d+', stack or ''):
        n = int(m.group(1)); text = served[n-1] if 0 < n <= len(served) else ''
        hits = [i+1 for i, l in enumerate(repo) if l == text]
        out.append('%s: %s' % (hits[0] if len(hits) == 1 else ('/'.join(map(str, hits[:3])) or '?'), text.strip()[:110]))
    return out

class Game:
    def __init__(self, W=907, H=510, dsf=1, port=9580, src=None, start=True):
        src = src or os.environ.get('GSRC') or DEFAULT_SRC
        self.site = tempfile.mkdtemp()
        s = open(src, encoding='utf-8').read()
        assert s.count(ANCHOR) == 1, 'index.html changed: update ANCHOR in tools/qa/harness.py'
        s = s.replace(ANCHOR, ANCHOR + "\nwindow.__g = function(s){ return eval(s); };\n")
        if os.environ.get('TRACE'):
            # where each mesh was put into the scene: the stack of its first add(), so a finding can name its source line
            tag = '<script src="three.min.js"></script>'
            assert s.count(tag) == 1, 'TRACE needs the portal build (tools/portal/build), which loads three.min.js locally'
            s = s.replace(tag, tag + TRACE_JS)
        open(os.path.join(self.site, 'index.html'), 'w', encoding='utf-8').write(s)
        for f in os.listdir(os.path.dirname(src)):
            if f != 'index.html' and os.path.isfile(os.path.join(os.path.dirname(src), f)): shutil.copy(os.path.join(os.path.dirname(src), f), self.site)
        if not os.path.exists(os.path.join(self.site, 'three.min.js')):
            shutil.copy(os.path.join(ROOT, 'electron', 'vendor', 'three.min.js'), self.site)
        self.srv = R.serve(self.site)
        subprocess.run(['pkill', '-f', 'remote-debugging-port=%d' % port]); time.sleep(0.3)
        self.chrome = subprocess.Popen([R.CHROME, '--headless=new', '--remote-debugging-port=%d' % port, '--user-data-dir=' + tempfile.mkdtemp(),
            '--window-size=%d,%d' % (W, H), '--hide-scrollbars', '--mute-audio', '--use-angle=metal',
            '--enable-gpu', '--ignore-gpu-blocklist', '--no-first-run', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        for _ in range(100):
            try: tabs = json.load(urllib.request.urlopen('http://127.0.0.1:%d/json' % port)); break
            except Exception: time.sleep(0.1)
        p = self.p = R.Page([t for t in tabs if t['type'] == 'page'][0]['webSocketDebuggerUrl'])
        p.call('Runtime.enable'); p.call('Page.enable')
        if os.environ.get('PHONE'):
            p.call('Emulation.setDeviceMetricsOverride', width=W, height=H, deviceScaleFactor=dsf, mobile=True)
            p.call('Emulation.setUserAgentOverride', userAgent=PHONE_UA)
            p.call('Emulation.setTouchEmulationEnabled', enabled=True, maxTouchPoints=5)
        else:
            p.call('Emulation.setDeviceMetricsOverride', width=W, height=H, deviceScaleFactor=dsf, mobile=False)
        pre = (SEED if os.environ.get('SEEDRANDOM') else '') + "window.__rn = performance.now.bind(performance);"
        if os.environ.get('NOMERGE'): pre += "window.__nfNoMapMerge = true;"   # scenery left unbatched (zscan.py)
        if os.environ.get('NOTILE'): pre += "window.__nfNoTile = true;"        # big faces stretched as they used to be
        p.call('Page.addScriptToEvaluateOnNewDocument', source=pre + R.LOCK_SHIM + R.TIME_SHIM)
        p.call('Page.navigate', url='http://127.0.0.1:%d/index.html' % self.srv.server_address[1])
        self.wait_ready()
        if start: self.start()
    def wait_ready(self):
        for _ in range(300):
            try:
                if self.p.js("!!window.__g && !document.getElementById('startbtn').disabled"): break
            except Exception: pass
            time.sleep(0.1)
        time.sleep(1.0)
    def reload(self):
        # the same browser profile, so whatever the game saved is still there (CONTINUE)
        self.p.call('Page.reload'); time.sleep(0.5); self.wait_ready()
    def start(self, virt_first=False):
        # virt_first: switch to virtual time BEFORE pressing PLAY, so the first frames of the run (the swoop
        # from the title, the era card) can be stepped and captured; otherwise 1.5 real seconds pass first.
        p = self.p
        if virt_first: p.js('window.__virt()'); p.game("rsTick = function(){}; 0")
        x, y = p.js("(()=>{const r=document.getElementById('startbtn').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()")
        for kind in ('mousePressed', 'mouseReleased'):
            p.call('Input.dispatchMouseEvent', type=kind, x=x, y=y, button='left', clickCount=1)
        if not virt_first:
            time.sleep(1.5)
            p.js('window.__virt()'); p.game("rsTick = function(){}; 0")
        p.game(R.AIM)
        p.js("window.__run = function(n, aim){ for(let i=0;i<n;i++){ if(aim) __g('__aimStep(true,'+(((i>>5)&1)?'true':'false')+')'); __step(1000/60); } }")
    def g(self, code): return self.p.game(code)
    def js(self, code): return self.p.js(code)
    def run(self, n, aim=True):
        while n > 0:
            k = min(n, 300); self.p.js('__run(%d,%s)' % (k, 'true' if aim else 'false')); n -= k
    def shot(self, path):
        d = self.p.call('Page.captureScreenshot', format='png')
        open(path, 'wb').write(base64.b64decode(d['data']))
    def close(self):
        try: os.killpg(self.chrome.pid, signal.SIGKILL)
        except Exception: pass
        self.srv.shutdown()
