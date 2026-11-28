"""CONTINUE: reach a checkpoint, reload the page, press CONTINUE, and check the run lands there with no swoop into
Giza, no Giza era card and the HUD showing. python3 tools/qa/continue.py"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
G = Game(port=9660)
try:
    G.g("godMode = true; chatRun('/tp 2'); closeChat(); tutStep = -1; 0")
    G.run(240, aim=False)
    before = G.g("JSON.stringify({stage: currentStage(), wave: waveIdx, era: currentEra, save: store.get('nf_save') ? 'yes' : 'no'})")
    print('before reload:', before)
    G.reload()
    print('title:', G.js("JSON.stringify({btn: document.getElementById('startbtn').textContent, where: document.getElementById('saveWhere') ? document.getElementById('saveWhere').textContent : ''})"))
    G.start(virt_first=True)
    G.run(3, aim=False)
    print('just after CONTINUE:', G.g("JSON.stringify({introT, intro: document.body.classList.contains('intro'), eracard: document.getElementById('eracard').classList.contains('on'), gun: gunGroup.visible, stage: currentStage(), wave: waveIdx, era: currentEra})"))
    G.run(120, aim=False)
    print('2s later:', G.g("JSON.stringify({stage: currentStage(), wave: waveIdx, alive: bots.filter(b=>b.alive).length, hp: player.hp})"))
    print('errors', G.p.errors[:4])
finally:
    G.close()
