"""Cutting the swoop from the title short (a key, a touch) must land exactly where letting it run does: HUD on,
weapon up, the player's own field of view. python3 tools/qa/intro_skip.py   (PHONE=1 skips with a touch)"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
PHONE = bool(os.environ.get('PHONE'))
STATE = ("JSON.stringify({introT: +introT.toFixed(2), intro: document.body.classList.contains('intro'), gun: gunGroup.visible,"
         " fov: +camera.fov.toFixed(2), want: DEFAULT_FOV})")
G = Game(844 if PHONE else 907, 390 if PHONE else 510, dsf=2 if PHONE else 1, port=9664, start=False)
try:
    G.start(virt_first=True)
    G.run(30, aim=False)
    print('mid-swoop: ', G.g(STATE))
    if PHONE:
        G.p.call('Input.dispatchTouchEvent', type='touchStart', touchPoints=[{'x': 200, 'y': 250}])
        G.p.call('Input.dispatchTouchEvent', type='touchEnd', touchPoints=[])
    else:
        G.p.call('Input.dispatchKeyEvent', type='keyDown', key='w', code='KeyW', windowsVirtualKeyCode=87)
        G.p.call('Input.dispatchKeyEvent', type='keyUp', key='w', code='KeyW', windowsVirtualKeyCode=87)
    G.run(5, aim=False)
    s = json.loads(G.g(STATE)); print('after skip:', s)
    print('PASS' if s['introT'] == 1 and not s['intro'] and s['gun'] and abs(s['fov'] - s['want']) < 0.01 else 'FAIL')
    print('errors', G.p.errors[:4])
finally:
    G.close()
