"""The opening as a reviewer sees it, on the virtual clock from the press of PLAY: the title, the swoop into first
person, the era card, the first enemies rising, wave 1 under way.
   python3 tools/qa/opening.py OUTDIR [W H]   (PHONE=1 for a phone)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
W = int(sys.argv[2]) if len(sys.argv) > 2 else 907; H = int(sys.argv[3]) if len(sys.argv) > 3 else 510
G = Game(W, H, dsf=2 if os.environ.get('PHONE') else 1, port=9651, start=False)
try:
    time.sleep(2.0); G.shot(out + '/0_title.png')
    G.start(virt_first=True)
    at = 0
    for f, name in [(1, '1_play'), (30, '2_swoop'), (60, '3_swoop'), (110, '4_landed'), (200, '5_rising'), (420, '6_wave1')]:
        G.run(f - at, aim=False); at = f
        if f == 1: G.g("godMode = true; 0")
        G.shot('%s/%s.png' % (out, name))
        print(name, G.g("JSON.stringify({introT: +introT.toFixed(2), fov: +camera.fov.toFixed(1), risen: bots.filter(b=>b.alive && !b.dormant).length, tut: tutStep})"), flush=True)
    print('errors', G.p.errors[:4])
finally:
    G.close()
