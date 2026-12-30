#!/usr/bin/env python3
"""China: the weapons loadout, then Xiangyang, and the way on to Lin'an."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from bugcheck import run, show

ok = True

# The engine change the whole Xiangyang redesign rests on. Before it, spawnBot() placed every actor at
# y=0 and left groundY unseeded, so the per-frame terrain code (which feeds a bot its own last height as
# curH) rejected any raised zone on the first frame and every frame after -- an enemy placed on a
# rampart stood inside the wall forever. Asserted against Birka's Borg, which is the only climbable
# plateau in the game that predates China, so this is testing the ENGINE and not the new map.
ok &= show("a bot spawned on raised ground stands on it, not inside it", run("""
  gameStarted = true;
  enterSwedenWorld('t');
  // the Borg's crown: a plateau height zone at BORG_H, with the rock's own collider under it
  var zone = heightZonesSweden.filter(function(z){ return z.type==='plateau'; })[0];
  if(!zone) throw new Error('Birka has no plateau zone to test against');
  var cx = (zone.x1+zone.x2)/2, cz = (zone.z1+zone.z2)/2;
  if(getTerrainHeight(cx, cz, undefined) < 1) throw new Error('the plateau is not actually raised');
  clearBots();
  var m = spawnBot(cx, cz, 0x808080, [cx,0,cz], [cx,0,cz], 'pistol', {skin:'hirdman', hp:100});
  var bd = m.userData.data;
  if(Math.abs(bd.groundY - zone.y) > 1e-6)
    throw new Error('spawned on the crown but groundY is '+bd.groundY+', expected '+zone.y);
  if(Math.abs(m.position.y - zone.y) > 1e-6)
    throw new Error('spawned on the crown but sits at y='+m.position.y.toFixed(2));
  // ...and it must STAY up there across frames rather than sinking once the per-frame rule runs
  for(var i=0;i<30;i++) animate();
  if(bd.groundY < zone.y - 0.2)
    throw new Error('the bot sank to '+bd.groundY.toFixed(2)+' after 30 frames');
  // a bot on flat ground is unaffected -- this must not have moved anything that already worked
  clearBots();
  var f = spawnBot(0, 24, 0x808080, [0,0,24], [0,0,24], 'knife', {skin:'draugr', hp:100});
  if(Math.abs(f.userData.data.groundY) > 1e-6) throw new Error('a bot on flat ground got groundY '+f.userData.data.groundY);
  clearBots();
  return 'plateau spawn holds '+zone.y.toFixed(1)+' across 30 frames; flat ground still 0';
"""))

# The same silhouette guard the Dane Axe carries, re-run for this weapon's own envelope. The box
# measure in bugcheck.py answers "is it on screen"; this answers "how big may it be", which is the
# question a two-hander actually has to keep answering -- the axe's own history is a tuning pass that
# shrank it because it measured a diagonal cylinder as a box and concluded it had no room left.
ok &= show("the Zhanmadao fills its frame and stays off the crosshair", run("""
  function applyM(M,x,y,z){ return {x:M[0]*x+M[4]*y+M[8]*z+M[12], y:M[1]*x+M[5]*y+M[9]*z+M[13], z:M[2]*x+M[6]*y+M[10]*z+M[14]}; }
  function silhouette(w, aspect){
    w.updateMatrixWorld(true);
    var p=w.userData.pos, s=w.scale.x;
    var tanV=Math.tan(75*Math.PI/180/2), tanH=tanV*aspect;
    var right=-9,left=9,top=-9,bottom=9,cross=9;
    function take(sx,sy,rad){
      right=Math.max(right,sx+rad); left=Math.min(left,sx-rad);
      top=Math.max(top,sy+rad); bottom=Math.min(bottom,sy-rad);
      cross=Math.min(cross, Math.max(0, Math.hypot(sx,sy)-rad));
    }
    w.traverse(function(m){
      if(!m.isMesh || !m.geometry) return;
      var g=m.geometry, M=m.matrixWorld;
      if(g.type==='CylinderGeometry'){
        var pr=g.parameters;
        for(var i=0;i<=24;i++){
          var f=i/24, q=applyM(M,0,(f-0.5)*pr.height,0);
          var r=pr.radiusBottom+(pr.radiusTop-pr.radiusBottom)*f;
          q.x+=p.x; q.y+=p.y; q.z+=p.z; if(q.z>-0.1) continue;
          take(q.x/(-q.z*tanH), q.y/(-q.z*tanV), (r*s)/(-q.z*tanV));
        }
      } else {
        var h=g._half||{x:0,y:0,z:0}, o=g._offset||{x:0,y:0,z:0};
        for(var a=-1;a<=1;a+=2) for(var b=-1;b<=1;b+=2) for(var c=-1;c<=1;c+=2){
          var q=applyM(M,o.x+a*h.x,o.y+b*h.y,o.z+c*h.z);
          q.x+=p.x; q.y+=p.y; q.z+=p.z; if(q.z>-0.1) continue;
          take(q.x/(-q.z*tanH), q.y/(-q.z*tanV), 0);
        }
      }
    });
    return {right:right,left:left,top:top,bottom:bottom,cross:cross};
  }
  var dao = chinaWeapons.filter(function(w){ return w.userData.name==='Zhanmadao'; })[0];
  if(!dao) throw new Error('no Zhanmadao in the China loadout');
  var m = silhouette(dao, 16/9);
  var swayX=(0.016+0.006+0.05)/(0.76*Math.tan(75*Math.PI/180/2)*(16/9));
  var riseY=(0.05+0.005)/(0.76*Math.tan(75*Math.PI/180/2));
  if(m.right > 0.93)        throw new Error('right edge at '+m.right.toFixed(2)+' -- it will clip the frame when it sways');
  if(m.right + swayX > 1.0) throw new Error('a hard flick takes it off the right of the frame');
  if(m.top   > 0.90)        throw new Error('the point is at '+m.top.toFixed(2)+' -- it clips the top');
  if(m.top + riseY > 1.0)   throw new Error('a hard flick takes the point off the top of the frame');
  if(m.left  < -0.02)       throw new Error('it has crossed to the left of the sight line');
  if(m.bottom > -1.35)      throw new Error('the grip ends at '+m.bottom.toFixed(2)+' -- inside the frame, so it hangs in mid-air');
  if(m.cross < 0.25)        throw new Error('only '+m.cross.toFixed(2)+' of clear screen around the crosshair');
  if(m.top < 0.70)          throw new Error('the point only reaches '+m.top.toFixed(2)+' -- the sabre has shrunk');
  return 'right '+m.right.toFixed(2)+' left '+m.left.toFixed(2)+' top '+m.top.toFixed(2)+
         ' bottom '+m.bottom.toFixed(2)+' crosshair '+m.cross.toFixed(2)+
         ' (worst-case sway: right '+(m.right+swayX).toFixed(2)+', top '+(m.top+riseY).toFixed(2)+')';
"""))

ok &= show("the China loadout is three weapons, each with a complete userData block", run("""
  if(typeof chinaWeapons === 'undefined') throw new Error('chinaWeapons is not defined');
  if(chinaWeapons.length !== 3) throw new Error('expected 3 weapons, got '+chinaWeapons.length);
  var names = chinaWeapons.map(function(w){ return w.userData.name; });
  ['Zhanmadao','Repeating Crossbow','Thunderclap Bomb'].forEach(function(n){
    if(names.indexOf(n) < 0) throw new Error(n+' is missing from chinaWeapons (have: '+names.join(', ')+')');
  });
  chinaWeapons.forEach(function(w){
    var u = w.userData;
    if(!u.pos || typeof u.pos.x !== 'number') throw new Error(u.name+': userData.pos is not a THREE.Vector3');
    if(typeof u.muzzleZ !== 'number') throw new Error(u.name+': no muzzleZ');
    if(typeof u.recoil !== 'number') throw new Error(u.name+': no recoil');
    if(!u.melee && !u.grenade && typeof u.magSize !== 'number')
      throw new Error(u.name+': a non-melee, non-grenade weapon needs a magSize');
  });
  // the Zhanmadao is the armour-answering melee weapon, the same role the Dane Axe plays
  var dao = chinaWeapons[0].userData;
  if(!dao.melee) throw new Error('the Zhanmadao is not melee');
  if(!dao.armourPierce || dao.armourPierce < 1.5) throw new Error('the Zhanmadao has no real armourPierce');
  // the crossbow is the rapid one: distinct from every single-shot bow/crossbow already in the game
  var xbow = chinaWeapons[1].userData;
  if(!xbow.auto) throw new Error('the Repeating Crossbow is not auto-fire');
  if(!(xbow.magSize >= 8)) throw new Error('the Repeating Crossbow magazine is only '+xbow.magSize+', too small to read as repeating');
  // the bomb is a grenade, the same mechanism the Naft Pot and Grenade Launcher already use
  var bomb = chinaWeapons[2].userData;
  if(!bomb.grenade) throw new Error('the Thunderclap Bomb does not use the grenade mechanic');
  if(!(bomb.splashRadius > 0)) throw new Error('the Thunderclap Bomb has no splashRadius');
  return names.join(', ')+' -- all present with complete userData';
"""))

# The crossbow's sight. Two things are being asserted and they fail in different ways: that the scope is
# wired to the engine's own mechanic at all, and that the spread it borrows while scoped is never left
# behind. The second is the one worth a test -- a narrowed spread that outlives the scope is invisible
# (the weapon simply becomes accurate forever) and there is a real path to it, because selectWeapon()
# only force-unscopes when the weapon you switch TO has no scope of its own.
ok &= show("the Repeating Crossbow is sighted, and the sight's steadying never outlives it", run("""
  gameStarted = true;
  enterXiangyangWorld('t');
  var xbow = chinaWeapons[1], u = xbow.userData;
  if(!u.scoped) throw new Error('the crossbow has no scope');
  if(!(u.scopeFov > 0 && u.scopeFov < DEFAULT_FOV))
    throw new Error('scopeFov '+u.scopeFov+' is not a zoom (default is '+DEFAULT_FOV+')');
  if(!(u.scopeSpread > 0 && u.scopeSpread < 1))
    throw new Error('scopeSpread '+u.scopeSpread+' is not a narrowing multiplier');
  var base = u.spread;

  // select it, and scope in and out: the FOV has to move and come back
  weapons = chinaWeapons; selectWeapon(1);
  camera.fov = DEFAULT_FOV;      // the title's camera has a lens of its own, which PLAY puts back
  setScope(false);
  if(camera.fov !== DEFAULT_FOV) throw new Error('unscoped fov is '+camera.fov);
  setScope(true);
  if(!scoped) throw new Error('setScope(true) did not take on a scoped weapon');
  if(camera.fov !== u.scopeFov) throw new Error('scoped fov is '+camera.fov+', expected '+u.scopeFov);
  setScope(false);
  if(camera.fov !== DEFAULT_FOV) throw new Error('fov did not return, it is '+camera.fov);

  // the spread itself is never written -- it is derived per shot -- so the stored value must be the
  // authored one at every point, scoped or not
  if(u.spread !== base) throw new Error('spread was mutated by scoping: '+u.spread+' vs '+base);
  setScope(true);
  if(u.spread !== base) throw new Error('spread is written while scoped: '+u.spread);

  // ...and it survives the two routes that would strand it: switching straight to ANOTHER scoped
  // weapon (which never passes through setScope(false)), and leaving the map mid-scope
  weapons = swedenWeapons; selectWeapon(1);        // the Hunnish Bow, also scoped
  if(u.spread !== base) throw new Error('spread stranded after a scoped->scoped switch: '+u.spread);
  weapons = chinaWeapons; selectWeapon(1); setScope(true);
  enterLinanWorld('t');
  if(u.spread !== base) throw new Error('spread stranded across a map change: '+u.spread);
  if(scoped) throw new Error('still scoped after changing map');

  // ...and the multiplier actually REACHES THE SHOT rather than merely sitting in userData. Measured
  // off the tracers the weapon really fires: aim down a fixed bearing, empty a magazine each way, and
  // compare how far the worst bolt strays from that bearing.
  enterXiangyangWorld('t');
  weapons = chinaWeapons; selectWeapon(1);
  camera.position.set(0, 1.7, 22); yaw = targetYaw = 0; pitch = targetPitch = 0;
  camera.rotation.set(0, 0, 0, 'YXZ');
  player.alive = true; player.hp = player.maxHp;
  // Hooked on firstHit(), which is the shot's OWN raycast and takes the bearing after spread has been
  // applied to it -- not on spawnTracer(), whose calls are dominated by the garrison shooting back.
  var origHit = firstHit, dirs = [], armed = false;
  firstHit = function(origin, dir, maxDist){
    if(armed && maxDist === 300){ dirs.push([dir.x, dir.y, dir.z]); armed = false; }
    return origHit.apply(null, arguments);
  };
  // The spread term is a function of performance.now(), and the harness's clock is a constant zero --
  // sin(0) is 0, so headlessly EVERY weapon in the game shoots dead straight and a spread test measures
  // nothing. Driven by hand here, for the length of the measurement only: changing the stub's clock
  // globally would move the fire-rate gate under every other check in the suite.
  var realNow = performance.now, tick = 0;
  performance.now = function(){ tick += 37; return tick; };
  var worstStray = function(on){
    setScope(on);
    clearBots();
    dirs.length = 0;
    for(var i=0;i<40;i++){
      // advance the clock BEFORE arming, so the frame's own raycasts are not mistaken for the shot --
      // the spread term is a function of time, so the shots have to be spread across frames to vary
      animate();
      u.ammo = u.magSize; u.reloading = false; u.reloadT = 0; lastShot = -99;
      armed = true; fire(); armed = false;
    }
    // the bearing is dead -z; stray is how far off it the bolt went, across both other axes
    var worst = 0;
    dirs.forEach(function(d){ var s = Math.sqrt(d[0]*d[0] + d[1]*d[1]); if(s > worst) worst = s; });
    return {n:dirs.length, worst:worst};
  };
  var hip = worstStray(false), aimed = worstStray(true);
  setScope(false);
  firstHit = origHit;
  performance.now = realNow;
  if(!hip.n || !aimed.n) throw new Error('no tracers were fired (hip '+hip.n+', aimed '+aimed.n+')');
  if(!(aimed.worst < hip.worst * 0.6))
    throw new Error('scoping did not tighten the cone: worst stray '+hip.worst.toFixed(4)
                    +' from the hip vs '+aimed.worst.toFixed(4)+' sighted');

  // the sight is really on the model, and attached to it
  var conn = globalThis.__connectivity ? globalThis.__connectivity(xbow, 1, 0.004) : null;
  if(conn && conn.orphans.length)
    throw new Error(conn.orphans.length+' floating part(s) on the crossbow');
  return 'fov '+DEFAULT_FOV+'->'+u.scopeFov+'; worst stray '+hip.worst.toFixed(4)+' from the hip vs '
         +aimed.worst.toFixed(4)+' sighted; stored spread still '+base+' everywhere';
"""))

ok &= show("Xiangyang is a real world: enterable, removable, reachable from /tp", run("""
  gameStarted = true;
  if(typeof xiangyangWorld === 'undefined') throw new Error('xiangyangWorld is not defined');
  if(typeof xiangyangColliders === 'undefined') throw new Error('xiangyangColliders is not defined');

  enterXiangyangWorld('test');
  if(!xiangyangWorld.parent) throw new Error('enterXiangyangWorld did not add the world to the scene');
  if(activeColliders !== xiangyangColliders) throw new Error('activeColliders was not swapped to Xiangyang');
  if(insideCollider(camera.position.x, camera.position.z, 0.45, 0))
    throw new Error('the player arrives inside geometry');
  if(weapons !== chinaWeapons) throw new Error('the China loadout was not equipped on entry');

  enterSwedenWorld('back');
  if(xiangyangWorld.parent) throw new Error('clearWorldGroups() does not remove xiangyangWorld');
  if(activeColliders !== swedenColliders) throw new Error('leaving did not restore Birka colliders');

  if(!adminTp(['xiangyang'])) throw new Error('/tp xiangyang did not work');
  if(!xiangyangWorld.parent) throw new Error('/tp xiangyang did not enter the world');
  return 'enter/leave/tp all clean, China loadout equipped';
"""))

# The rampart is the point of this map, and it only exists if a defender can actually stand on it.
ok &= show("the wall carries a real rampart, reachable by its own stair", run("""
  gameStarted = true;
  enterXiangyangWorld('t');
  // the walk itself: a plateau at the wall's height, over the wall's own footprint
  var walk = heightZonesXiangyang.filter(function(z){ return z.type==='plateau' && Math.abs(z.y-XY_WALL_H)<1e-6; });
  if(!walk.length) throw new Error('the wall has no rampart plateau at all');
  var onWalk = walk.filter(function(z){ return z.x1 < -8 && z.x2 > -12; })[0];
  if(!onWalk) throw new Error('no rampart bay covers x=-10, where the garrison is meant to stand');
  if(Math.abs(getTerrainHeight(-10, XY_WALL_Z, undefined) - XY_WALL_H) > 1e-6)
    throw new Error('terrain at x=-10 on the wall reads '+getTerrainHeight(-10,XY_WALL_Z,undefined));
  // a bot put up there stays up there -- the whole reason the engine fix exists
  clearBots();
  var m = spawnBot(-10, XY_WALL_Z, 0x808080, [-10,0,XY_WALL_Z], [-10,0,XY_WALL_Z], 'pistol',
                   {skin:'songcrossbowman', hp:100});
  if(Math.abs(m.userData.data.groundY - XY_WALL_H) > 1e-6)
    throw new Error('a crossbowman on the wall seeded groundY '+m.userData.data.groundY);
  // ...across a long run, with the player far away and out of his line, so he is on the WANDER branch
  // the whole time -- which is exactly the case that used to walk him off a 2.7-wide walk in under a
  // second. The leash in xiangyangTick() is what holds him.
  camera.position.set(0, 1.7, 26);
  for(var i=0;i<300;i++) animate();
  if(m.userData.data.groundY < XY_WALL_H - 0.3)
    throw new Error('he sank to '+m.userData.data.groundY.toFixed(2)+' after 300 frames of wandering');
  if(Math.abs(m.position.z - XY_WALL_Z) > XY_WALL_T)
    throw new Error('he wandered to z='+m.position.z.toFixed(2)+', off the wall entirely');
  clearBots();
  // the stair on the inside face: a ramp zone that actually reaches the walk
  var stair = heightZonesXiangyang.filter(function(z){ return z.type==='ramp' && z.axisX===false
                 && Math.max(z.y1,z.y2) >= XY_WALL_H-1e-6 && z.z2 < XY_WALL_Z; })[0];
  if(!stair) throw new Error('there is no stair up the inside of the wall');
  var lowZ = (stair.y1 > stair.y2) ? stair.z2 : stair.z1;
  if(Math.abs(getTerrainHeight((stair.x1+stair.x2)/2, lowZ, undefined)) > 0.2)
    throw new Error('the stair does not start at ground level');
  return 'rampart at '+XY_WALL_H+' over '+walk.length+' bays, a crossbowman holds it, and a stair reaches it';
"""))

# The breach: shut is a solid bay with no way through it; open is a climbable pile with no collider.
# Re-derivable state on the fjordSetPlank pattern, so entering, dying or /tp-ing can never disagree.
ok &= show("the breach is re-derivable state: solid bay, then a pile you climb", run("""
  gameStarted = true;
  enterXiangyangWorld('t');
  var bx = (XY_BREACH_X0+XY_BREACH_X1)/2;
  if(xiangyangBreached) throw new Error('the wall is already breached on a fresh entry');
  if(!xyBreachWall.visible) throw new Error('the intact bay is not visible while the wall is whole');
  if(xyBreachRubble.visible) throw new Error('the rubble is visible before anything has come down');
  if(!insideCollider(bx, XY_WALL_Z, 0.45, 0)) throw new Error('the intact bay does not block the gap');
  if(heightZonesXiangyang.indexOf(xyBreachZone[0]) >= 0) throw new Error('the rubble ramp exists before the breach');

  xiangyangSetBreach(true);
  if(xyBreachWall.visible) throw new Error('the intact bay is still visible after the breach');
  if(!xyBreachRubble.visible) throw new Error('no rubble after the breach');
  if(insideCollider(bx, XY_WALL_Z, 0.45, 0)) throw new Error('the breach is still solid');
  // and it must be CLIMBABLE from the outside: ground at the foot, rising to a crest on the wall line
  var foot = getTerrainHeight(bx, XY_WALL_Z+XY_WALL_T/2+2.0, undefined);
  var crest = getTerrainHeight(bx, XY_WALL_Z, undefined);
  if(crest <= foot + 1.5) throw new Error('the rubble does not rise: foot '+foot.toFixed(2)+' crest '+crest.toFixed(2));
  var inside = getTerrainHeight(bx, XY_WALL_Z-XY_WALL_T/2-2.0, undefined);
  if(inside > crest - 1.5) throw new Error('the rubble does not fall away on the city side');

  // re-entry always puts the wall back up, whatever the last visit left
  enterXiangyangWorld('t');
  if(xiangyangBreached) throw new Error('re-entering left the wall breached');
  if(!insideCollider(bx, XY_WALL_Z, 0.45, 0)) throw new Error('re-entering left the gap open');
  if(heightZonesXiangyang.indexOf(xyBreachZone[0]) >= 0) throw new Error('re-entering left the rubble ramp in place');
  // calling it twice is a no-op, not a second splice
  xiangyangSetBreach(true); xiangyangSetBreach(true);
  var n = heightZonesXiangyang.filter(function(z){ return z===xyBreachZone[0]; }).length;
  if(n !== 1) throw new Error('the rubble ramp is in the zone list '+n+' times');
  return 'solid bay blocks; breached it rises '+(crest-foot).toFixed(1)+' to a crest and falls away inside';
"""))

# The gate is its own switch, and the leg OPENS with it open -- the garrison has come out to fight.
ok &= show("the gate is a door on hinges: it swings, and what blocks you is what you can see", run("""
  gameStarted = true;
  enterXiangyangWorld('t');
  if(xyGateShut) throw new Error('the leg starts with the gate shut');
  if(xyGateSwing !== 1) throw new Error('entering did not snap the leaves open, swing is '+xyGateSwing);
  if(insideCollider(0, XY_WALL_Z, 0.45, 0)) throw new Error('the open gate is still solid');
  // thrown open the leaves stand across the road inside, and are solid there
  if(!insideCollider(XY_GATE_HW, XY_WALL_Z-3.0, 0.30, 0))
    throw new Error('the open leaves are not solid where they stand');
  xiangyangSetGate(true);
  if(xyGateSwing !== 1) throw new Error('shutting teleported the leaves rather than swinging them');
  // it takes real time: half a second in it is still moving, and not yet solid across the passage
  for(var i=0;i<30;i++) xiangyangGateTick(0.016);
  if(!(xyGateSwing > 0.4 && xyGateSwing < 0.9)) throw new Error('mid-swing reads '+xyGateSwing);
  for(var j=0;j<140;j++) xiangyangGateTick(0.016);
  if(xyGateSwing !== 0) throw new Error('it never finished shutting; swing '+xyGateSwing);
  if(!insideCollider(0, XY_WALL_Z, 0.45, 0)) throw new Error('the shut gate does not block the passage');
  if(insideCollider(XY_GATE_HW, XY_WALL_Z-3.0, 0.30, 0))
    throw new Error('the leaves are still solid across the road after shutting');
  // the pivots really turned; the leaves are not merely flagged
  if(Math.abs(xyGateLeaves[0].pivot.rotation.y) > 1e-6) throw new Error('the shut leaf is not square in the arch');
  xiangyangSetGate(false);
  for(var k=0;k<140;k++) xiangyangGateTick(0.016);
  if(Math.abs(Math.abs(xyGateLeaves[0].pivot.rotation.y) - XY_GATE_ARC) > 1e-6)
    throw new Error('the open leaf did not reach its stop');
  enterXiangyangWorld('t');
  if(xyGateShut) throw new Error('re-entering left the gate shut');
  return 'open on arrival, swings shut over ~1.6s, solid only where the timber actually is';
"""))

# The user asked for this by name: the door opens when the boss comes. It is derived from the stage,
# so it is open whether you walked into the boss or respawned into it.
ok &= show("the gate swings open for the boss, having been barred behind the sortie", run("""
  gameStarted = true;
  var d = {name:'China', legs:CHINA_LEGS};
  var want = [false, true];           // the sortie comes out through it; then it is barred
  var seen = [];
  for(var w=0; w<2; w++){             // tripWave is 0-based; 0 and 1 are the two waves
    jumpToDestStage(d, 0, w);
    for(var i=0;i<140;i++) xiangyangGateTick(0.016);
    seen.push('w'+(w+1)+(xyGateShut?':shut':':open'));
    if(xyGateShut !== want[w]) throw new Error('wave '+(w+1)+' gate reads '+(xyGateShut?'shut':'open'));
    if(insideCollider(0, XY_WALL_Z, 0.45, 0) !== want[w])
      throw new Error('wave '+(w+1)+' passage does not match the leaves');
  }
  jumpToDestStage(d, 0, 2);           // tripWave === waves.length is the boss stage
  if(!bossActive) throw new Error('stage 3 did not put the boss up');
  if(xyGateShut) throw new Error('the boss came and the gate stayed shut');
  for(var j=0;j<140;j++) xiangyangGateTick(0.016);
  if(xyGateSwing !== 1) throw new Error('the gate never finished opening for the boss');
  if(insideCollider(0, XY_WALL_Z, 0.45, 0)) throw new Error('the passage is still barred at the boss');
  // and the road THROUGH the arch is genuinely open its whole length, not just at the threshold
  var blocked = [];
  for(var z=8.0; z>=-6.0; z-=0.25){
    var hh = getTerrainHeight(0, z, 0);
    if(insideCollider(0, z, 0.42, hh)) blocked.push(z.toFixed(2));
  }
  if(blocked.length) throw new Error('the road in is still blocked at z='+blocked.slice(0,5).join(','));
  // with it shut, that same road is not passable -- so the sweep above is measuring the door
  jumpToDestStage(d, 0, 1); for(var m=0;m<140;m++) xiangyangGateTick(0.016);
  var anyBlocked = false;
  for(var z2=2.0; z2>=-2.0; z2-=0.25) if(insideCollider(0, z2, 0.42, getTerrainHeight(0,z2,0))) anyBlocked = true;
  if(!anyBlocked) throw new Error('the shut gate does not close that road at all');
  return seen.join(' ')+' -> boss: it grinds open and the road through the arch is clear end to end';
"""))

# The camp's supply wagon was drawn with both its wheels at CZ+0.95 instead of CZ+sd*0.95 — the pair
# ended up on the far side, and from the side you actually walk past it the wagon stood in mid-air.
# Nothing caught it: every mesh was connected to its neighbours, so the floating-scenery sweep was
# satisfied by a bed resting on nothing but its own side boards.
ok &= show("the supply wagon stands on four wheels, one at each end of each axle", run("""
  gameStarted = true;
  enterXiangyangWorld('t');
  var wheels = [];
  xiangyangWorld.traverse(function(o){
    if(!o.isMesh || !o.geometry || !o.geometry.parameters) return;
    var p = o.geometry.parameters;
    // a wheel: a cylinder of radius 0.62 laid on its side
    if(p.radiusTop === 0.62 && p.height === 0.20 && Math.abs(o.rotation.x - Math.PI/2) < 1e-6)
      wheels.push([Math.round(o.position.x*100)/100, Math.round(o.position.y*100)/100,
                   Math.round(o.position.z*100)/100]);
  });
  if(wheels.length !== 4) throw new Error('found '+wheels.length+' wheels, expected 4');
  var xs = {}, zs = {};
  wheels.forEach(function(w){ xs[w[0]]=1; zs[w[2]]=1; });
  if(Object.keys(xs).length !== 2 || Object.keys(zs).length !== 2)
    throw new Error('the four wheels are not one at each corner: '+JSON.stringify(wheels));
  wheels.forEach(function(w){
    if(Math.abs(w[1] - 0.62) > 1e-6) throw new Error('a wheel rides at y='+w[1]+', off the ground');
  });
  return '4 wheels at y0.62, two axle lines and two tracks: '+JSON.stringify(wheels);
"""))

# The trebuchet is a machine, not a prop: it cycles, it looses, and a stone lands somewhere real.
ok &= show("the trebuchet winds, looses, and lands a stone where it was aimed", run("""
  gameStarted = true;
  enterXiangyangWorld('t');
  if(!xyTreb) throw new Error('there is no trebuchet');
  if(xyTreb.state !== 'wind') throw new Error('it does not start winding, it starts '+xyTreb.state);
  var landed = null;
  trebLooseAt(6.0, XY_WALL_Z, function(x,z){ landed = [x,z]; });
  // run it forward far enough to cover hold -> loose -> the stone's whole flight
  var seen = {};
  for(var i=0;i<400;i++){ xiangyangTrebTick(0.016, i*0.016); seen[xyTreb.state]=1; if(landed) break; }
  if(!landed) throw new Error('400 ticks and nothing landed; state is '+xyTreb.state);
  if(Math.abs(landed[0]-6.0) > 1e-6 || Math.abs(landed[1]-XY_WALL_Z) > 1e-6)
    throw new Error('it landed at '+landed+' rather than where it was aimed');
  if(!seen['loose']) throw new Error('it never passed through the loose state');
  if(!xyTreb.dust.visible) throw new Error('no dust where the stone hit');
  // and it recovers back to winding on its own, ready to fire again
  for(var j=0;j<600 && xyTreb.state!=='wind'; j++) xiangyangTrebTick(0.016, j*0.016);
  if(xyTreb.state !== 'wind') throw new Error('it never returned to winding; stuck in '+xyTreb.state);
  if(xyTreb.stone.parent !== xyTreb.sling) throw new Error('it did not reload the stone into its sling');
  return 'wind -> hold -> loose -> flight -> impact at the aim point -> reloaded and winding again';
"""))

# The ladder, and the thing that makes it a siege: each wave is fought at a different HEIGHT.
ok &= show("the two waves are fought in the field and on the wall, and the wall comes down for the boss", run("""
  gameStarted = true;
  var d = {name:'China', legs:CHINA_LEGS};

  // WAVE ONE -- the sortie. Gate open, infantry in the field, crossbowmen up on the wall.
  jumpToDestStage(d, 0, 0);
  if(xyGateShut) throw new Error('wave one has the gate shut, so nothing can have sortied');
  if(xiangyangBreached) throw new Error('wave one already has the wall down');
  var inf = bots.filter(function(b){ return b.skin==='songinfantry'; });
  var xb  = bots.filter(function(b){ return b.skin==='songcrossbowman'; });
  if(inf.length !== 3 || xb.length !== 2) throw new Error('wave one is '+inf.length+' infantry / '+xb.length+' crossbowmen');
  inf.forEach(function(b){
    if(b.groundY > 0.5) throw new Error('an infantryman spawned at height '+b.groundY.toFixed(2)+' -- he belongs in the field');
    if(b.mesh.position.z < XY_WALL_Z) throw new Error('an infantryman sortied to the wrong side of the wall');
  });
  xb.forEach(function(b){
    if(Math.abs(b.groundY - XY_WALL_H) > 1e-6)
      throw new Error('a crossbowman is at height '+b.groundY.toFixed(2)+', not up on the rampart at '+XY_WALL_H);
  });

  // WAVE TWO -- under the wall. The gate is shut and EVERY enemy is up on the walk: this wave cannot
  // be answered in melee at all, which is the whole reason it exists.
  jumpToDestStage(d, 0, 1);
  if(!xyGateShut) throw new Error('wave two left the gate open');
  if(xiangyangBreached) throw new Error('wave two already breached the wall');
  if(!bots.length) throw new Error('wave two spawned nothing');
  bots.forEach(function(b){
    if(Math.abs(b.groundY - XY_WALL_H) > 1e-6)
      throw new Error('wave two has a '+b.skin+' at height '+b.groundY.toFixed(2)+' -- it is meant to be fought entirely on the wall');
  });

  // THE BOSS -- the breach. The wall is down for him and for nobody before him.
  jumpToDestStage(d, 0, 2);
  if(!xiangyangBreached) throw new Error('the boss did not bring the wall down');

  // ...and going back to wave one puts the wall and the gate back where wave one wants them
  jumpToDestStage(d, 0, 0);
  if(xiangyangBreached || xyGateShut) throw new Error('returning to wave one did not re-derive the map');
  return 'field sortie under covering fire; a wall that can only be shot at; then the breach';
"""))

# Every pool is checked on ITS OWN ground. The shared sweep in bugcheck.py tests west/east at curH 0,
# which is the right question for a field and the wrong one for a rampart -- a wall spawn point sits on
# top of a collider that is only passable to someone already at its height.
ok &= show("both of Xiangyang's spawn grounds are clear, each at its own height", run("""
  gameStarted = true;
  var d = {name:'China', legs:CHINA_LEGS};
  jumpToDestStage(d, 0, 0);
  var bad = [];
  XIANGYANG_FIELD.forEach(function(p){
    if(insideCollider(p[0],p[1],0.6,0)) bad.push('field '+p);
    if(getTerrainHeight(p[0],p[1],undefined) > 0.2) bad.push('field '+p+' is not at ground level');
  });
  XIANGYANG_WALL.forEach(function(p){
    var h = getTerrainHeight(p[0],p[1],undefined);
    if(Math.abs(h-XY_WALL_H) > 1e-6) bad.push('wall '+p+' reads height '+h.toFixed(2));
    if(insideCollider(p[0],p[1],0.6,h)) bad.push('wall '+p+' is inside geometry even at rampart height');
  });
  if(bad.length) throw new Error(bad.join('; '));
  // no wall point may sit on the bay that comes down, or its man is left standing in mid-air
  var onDoomed = XIANGYANG_WALL.filter(function(p){ return p[0] > XY_BREACH_X0-0.8 && p[0] < XY_BREACH_X1+0.8; });
  if(onDoomed.length) throw new Error('wall spawns on the bay that collapses: '+JSON.stringify(onDoomed));
  var badRig = bots.filter(function(b){ return !b.mesh.userData.bodyMeshes || !b.mesh.userData.marker; });
  if(badRig.length) throw new Error(badRig.length+' actors are missing rig parts');
  return XIANGYANG_FIELD.length+' field, '+XIANGYANG_WALL.length+' wall -- all clear';
"""))

ok &= show("the commander's strike is thrown by the real trebuchet, at the marked ground", run("""
  gameStarted = true; var wasGod = godMode; godMode = true;
  var d = {name:'China', legs:CHINA_LEGS};
  jumpToDestStage(d, 0, XIANGYANG_WAVES.length);
  var boss = bots.filter(function(b){ return b.boss; })[0];
  if(!boss) throw new Error('no boss on the boss stage');
  // stand still, in range, and let him call one down
  camera.position.set(XIANGYANG_BOSS.x + 5, 1.7, XIANGYANG_BOSS.z + 5);
  var fired = false;
  for(var i=0;i<900 && !fired;i++){
    camera.position.set(XIANGYANG_BOSS.x + 5, 1.7, XIANGYANG_BOSS.z + 5);
    animate();
    if(xyTreb.flight || xyTreb.state==='loose') fired = true;
  }
  if(!fired) throw new Error('the commander never signalled the trebuchet in 900 frames');
  // the stone has to be going where the player was marked, not at the wall's default bay
  for(var j=0;j<400 && !xyTreb.flight;j++) animate();
  if(!xyTreb.flight) throw new Error('it loosed but no stone is in flight');
  // within a stride of where the player was standing when he signalled -- the camera settles a little
  // inside the frame before the boss reads it, so this is aimed AT THE PLAYER rather than at a fixed
  // point, which is the property that matters
  var miss = Math.hypot(xyTreb.flight.x1 - camera.position.x, xyTreb.flight.z1 - camera.position.z);
  if(miss > 1.5)
    throw new Error('the stone is aimed at '+xyTreb.flight.x1.toFixed(1)+','+xyTreb.flight.z1.toFixed(1)+
                    ' -- '+miss.toFixed(1)+' from the player, so it is not aimed at them at all');
  // and it must NOT be the idle default, which throws at the wall bay far behind
  if(Math.abs(xyTreb.flight.z1 - XY_WALL_Z) < 0.5)
    throw new Error('it threw at the wall on its idle clock rather than at the marked ground');
  godMode = wasGod;
  return 'signalled, loosed, and the stone is on its way to the marked ground';
"""))

ok &= show("the Siege Commander stands on the rubble of a wall that is already down, and you can walk to him", run("""
  gameStarted = true;
  var d = {name:'China', legs:CHINA_LEGS};
  jumpToDestStage(d, 0, XIANGYANG_WAVES.length);
  var boss = bots.filter(function(b){ return b.boss; })[0];
  if(!boss) throw new Error('no boss on the boss stage');
  if(boss.skin !== 'songcommander') throw new Error('Xiangyang ends on a '+boss.skin);
  if(!xiangyangBreached) throw new Error('the boss is fought with the wall still whole');
  // on the crest of the rubble, on its surface, clear of what is left of the wall either side
  var bossY = getTerrainHeight(XIANGYANG_BOSS.x, XIANGYANG_BOSS.z, undefined);
  if(Math.abs(boss.groundY - bossY) > 0.05) throw new Error('he stands at height '+boss.groundY.toFixed(2)+' where the rubble is at '+bossY.toFixed(2));
  if(insideCollider(XIANGYANG_BOSS.x, XIANGYANG_BOSS.z, boss.radius, bossY)) throw new Error('the commander spawns inside the wall');
  // and the player can actually walk to him from where a death puts them
  var R=0.45, step=0.5, seen={}, sp=usableSpawns()[0], stack=[[sp.x,sp.z]], best=1e9;
  seen[Math.round(sp.x/step)+','+Math.round(sp.z/step)]=1;
  var guard=0;
  while(stack.length && guard++ < 40000){
    var c=stack.pop();
    best=Math.min(best, Math.hypot(c[0]-XIANGYANG_BOSS.x, c[1]-XIANGYANG_BOSS.z));
    [[step,0],[-step,0],[0,step],[0,-step]].forEach(function(dv){
      var nx=c[0]+dv[0], nz=c[1]+dv[1], k=Math.round(nx/step)+','+Math.round(nz/step);
      if(seen[k]) return;
      if(Math.abs(nx)>28 || Math.abs(nz)>28) return;
      var h=getTerrainHeight(nx,nz,undefined);
      if(insideCollider(nx,nz,R,h)) return;
      seen[k]=1; stack.push([nx,nz]);
    });
  }
  if(best > 2.0) throw new Error('the closest reachable point to the commander is '+best.toFixed(2)+' away -- he is walled off');
  return 'fought at z='+XIANGYANG_BOSS.z+' in the breach, reachable to within '+best.toFixed(2);
"""))


ok &= show("the whole trip plays through: Xiangyang hands on to Lin'an, and Lin'an sends you home", run("""
  gameStarted = true; var wasGod = godMode; godMode = true;
  // China is now the road that opens the endgame: the Palace Marshal falling normally arms 'agesgate' and takes the
  // player straight to the Sum of Ages instead of home to Cairo. That handoff is finalcheck.py's subject, and
  // letting it fire in here would spawn the final boss inside this test's own kill loop. campaignComplete
  // suppresses it -- a real, supported state (the ending has been seen) in which Lin'an does come home -- so
  // this test keeps testing what it is named for: that China's two legs chain and the card remembers.
  var wasComplete = campaignComplete; campaignComplete = true;
  var d = {name:'China', legs:CHINA_LEGS};
  jumpToDestStage(d, 0, 0);
  for(var w=0; w<XIANGYANG_WAVES.length+1; w++){
    bots.forEach(function(b){ if(b.alive) damageBot(b, 1e6); });
    for(var i=0;i<600 && !bots.some(function(b){return b.alive;}); i++) animate();
  }
  if(bossActive) throw new Error('Xiangyang\\'s boss bar is still up after he fell');
  for(var i=0;i<900;i++) animate();
  if(inHub) throw new Error('clearing Xiangyang went home instead of on to Lin\\'an');
  var leg = curLeg();
  if(!leg || leg.place !== 'Lin\u2019an') throw new Error('Xiangyang handed on to '+(leg ? leg.place : 'nowhere'));
  if(xiangyangWorld.parent) throw new Error('Xiangyang is still in the scene on the next leg');
  if(!linanWorld.parent) throw new Error('the road did not lead to Lin\\'an');
  if(tripWave !== 0) throw new Error('Lin\\'an started at wave '+(tripWave+1));

  for(var w2=0; w2<LINAN_WAVES.length+1; w2++){
    bots.forEach(function(b){ if(b.alive) damageBot(b, 1e6); });
    for(var i=0;i<600 && !bots.some(function(b){return b.alive;}); i++) animate();
  }
  if(bossActive) throw new Error('the Marshal\\'s boss bar is still up after he fell');
  for(var i=0;i<900;i++) animate();
  if(!inHub) throw new Error('clearing the Marshal did not send the player home');
  if(tripDest) throw new Error('the trip did not end on the Marshal');
  // ...and the booth has to REMEMBER it. `done` was read in three places and written in none, so a
  // cleared road stayed on sale at full price and buying it again started the trip over. The card is
  // found by name because tripDest is the literal go() builds, not the DESTINATIONS entry itself.
  var card = DESTINATIONS.filter(function(d){ return d.name === 'China'; })[0];
  if(!card) throw new Error('China is not on the board at all');
  if(!card.done) throw new Error('China still reads as unwalked after the Marshal fell');
  if(destState(card).cls !== 'done') throw new Error('the card does not show as completed');
  var before = balance();
  buyTicket(card);
  if(balance() !== before) throw new Error('a completed road was sold again, for '+(before-balance())+' stars');
  if(tripDest) throw new Error('a completed road started a second trip');
  godMode = wasGod; campaignComplete = wasComplete;
  return 'Xiangyang -> Lin\\'an -> home, and the card reads walked and cannot be re-sold';
"""))

sys.exit(0 if ok else 1)
