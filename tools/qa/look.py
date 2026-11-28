"""A still of any place, after N frames there: python3 tools/qa/look.py OUT.png "chatRun('/tp nile')" [frames] [W H]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
out, go = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 30
W = int(sys.argv[4]) if len(sys.argv) > 4 else 907; H = int(sys.argv[5]) if len(sys.argv) > 5 else 510
G = Game(W, H, dsf=2 if os.environ.get('PHONE') else 1, port=9655)
try:
    G.g("godMode = true; %s; if(typeof closeChat==='function') closeChat(); tutStep = -1; 0" % go)
    G.run(n, aim=False); G.shot(out)
    print('errors', G.p.errors[:4])
finally:
    G.close()
