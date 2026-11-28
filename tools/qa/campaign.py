"""The whole game through its own transitions (no /tp): waves, the Nile, bosses, the hub, every road bought from
the booth in turn, the Gate of Ages, the Sum of Ages, the Nile bank. Logs each change of place."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Game
G = Game(907, 510, port=9621)
STATE = r"""JSON.stringify((()=>{ const names={pyramidOverworld,greekOverworld,romanOverworld,islamicOverworld,mexicoOverworld,aztecOverworld,aztecMarketOverworld,swedenOverworld,ladogaOverworld,fjordWorld,xiangyangWorld,linanWorld,pyramidDungeon,greekDungeon,nileWorld,hydraArena,colosseumArena,ifritArena,nileBankWorld,agesArena};
  let map='?'; for(const k in names) if(names[k].parent===scene){ map=k; break; }
  return {map, trip: tripDest ? tripDest.name+'/'+tripLeg+'/'+tripWave : '-', wave: waveIdx, boss: bossActive, pending, inHub, done: DESTINATIONS.filter(d=>d.legs&&d.done).map(d=>d.name).join(','),
          complete: campaignComplete, alive: bots.filter(b=>b.alive).length, banner: bannerNow()}; })())"""
try:
    G.g("godMode = true; tutStep = -1; 0")
    last = None; t0 = time.time(); steps = 0; bought = []
    while steps < 900:
        steps += 1
        G.run(60, aim=False)
        s = json.loads(G.g(STATE))
        key = (s['map'], s['trip'], s['wave'], s['boss'], s['pending'], s['inHub'], s['complete'])
        if key != last:
            print('%5d  %-22s trip=%-26s wave=%s boss=%-5s pending=%-9s hub=%-5s done=[%s] banner=%r' % (steps, s['map'], s['trip'], s['wave'], s['boss'], s['pending'], s['inHub'], s['done'], s['banner'][:60]), flush=True)
            last = key
        if s['complete']: print('ENDING REACHED after', steps, 'steps'); break
        if s['alive'] and not s['pending']:
            G.g("bots.forEach(b=>{ if(b.alive) damageBot(b, 1e9, b.mesh.position); }); 0")
        elif s['inHub'] and not s['pending']:
            nxt = G.g("(()=>{ const d = DESTINATIONS.find(d=>d.legs && !d.done && destState(d).cls==='buyable'); if(!d) return ''; player.score += d.price; buyTicket(d); return d.name; })()")
            if nxt: bought.append(nxt)
    print('bought:', bought, '| real time %.0fs' % (time.time()-t0))
    print('errors:', [e for e in G.p.errors if 'throttled' not in e][:10])
finally:
    G.close()
