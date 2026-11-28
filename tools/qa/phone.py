"""The title and the first seconds of wave 1 on three phone sizes held sideways: PHONE=1 python3 tools/qa/phone.py OUTDIR"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for W, H in [(844, 390), (667, 375), (932, 430)]:
    G = Game(W, H, dsf=2, port=9649, start=False)
    try:
        time.sleep(1.5); G.shot('%s/%dx%d_0_title.png' % (out, W, H))
        G.start(); G.g("godMode = true; 0")
        G.run(30, aim=False); G.shot('%s/%dx%d_1_0.5s.png' % (out, W, H))
        G.run(150, aim=False); G.shot('%s/%dx%d_2_3s.png' % (out, W, H))
        print(W, H, G.g("JSON.stringify({touch: isTouch, risen: bots.filter(b=>b.alive && !b.dormant).length, alive: bots.filter(b=>b.alive).length})"), flush=True)
    finally:
        G.close()
