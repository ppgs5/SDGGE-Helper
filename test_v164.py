# -*- coding: utf-8 -*-
"""v164 验证: v0.126 audit 修复
① weapon_traits 补齐 39/9；② 贝利武装 POWER+10%；③ Ex-S 觉醒保底公式
④ 单位技能 MP/减伤/防御/机动；⑤ 计算页开关写回 team；⑥ 技能气势/暴击技必暴/MAP 计算；⑦ 启动不再锁死
"""
import json, os, subprocess, time
from playwright.sync_api import sync_playwright
HERE = '/root/workspace/ggen_app'; PORT = 9214

srv = subprocess.Popen(['python3', '-m', 'http.server', str(PORT)], cwd=os.path.join(HERE, 'web'),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2); errors = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 420, 'height': 1000}); pg.set_default_timeout(120000)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_selector('#splash', state='hidden'); pg.wait_for_timeout(1200)

        r = pg.evaluate("""() => {
          const out = {};
          const hades = wTraitsOf(102900075005, null, true).filter(t => t.level === 5 && t.trait_type === 39);
          const mapw = wTraitsOf(142000085007, null, true).filter(t => t.level === 5 && t.trait_type === 9);
          out.hades = hades[0] ? hades[0].trait_value : null;
          out.mapw = mapw[0] ? mapw[0].trait_value : null;

          const u = q1('SELECT * FROM units WHERE id=1420000850');
          const ch = q1('SELECT * FROM characters WHERE id=1420000102');
          const w = q1('SELECT * FROM weapons WHERE id=142000085006');
          const meta = metaOf(u.id);
          const cb = charBonus(ch.id, 'supercharged', {passive:true, cpassive:true, skills:false, condAll:true, first:false, unitId:u.id, upassive:true, multiPhase:false, pSpU:true, ussp:false, enemyMeta:null}, meta);
          const base = weaponCalcBase({u, ch, w, first:false, pSpU:true, fdth:false, mp0:0, cBonus:cb, vigor:'supercharged', uSk:true, passive:true, cpassive:true, skills:false, ca:true, mp:false, sspOn:false, crit:false, uMeta:meta});
          out.belliPower = cb.power || 0; out.basePowerPct = base.powerPct || 0;
          const d0 = Engine.damageWithWeapon(10000, base.cAtk, w, [], 5, 20000, 750, {vigor:'supercharged', crit:false, ee:base.ee, powerPctAdd:0});
          const d1 = Engine.damageWithWeapon(10000, base.cAtk, w, [], 5, 20000, 750, {vigor:'supercharged', crit:false, ee:base.ee, powerPctAdd:base.powerPct || 0});
          out.powerBoost = [d0.effPower, d1.effPower];

          const ue = q1('SELECT * FROM units WHERE id=1085000450');
          const che = q1('SELECT * FROM characters WHERE id=1350000500');
          const we = q1('SELECT * FROM weapons WHERE id=108500045005');
          const me = metaOf(ue.id);
          const cbe = charBonus(che.id, 'supercharged', {passive:true, cpassive:true, skills:false, condAll:true, first:false, unitId:ue.id, upassive:true, multiPhase:false, pSpU:true, ussp:false, enemyMeta:null}, me);
          const be = weaponCalcBase({u:ue, ch:che, w:we, first:false, pSpU:true, fdth:false, mp0:0, cBonus:cbe, vigor:'supercharged', uSk:true, passive:true, cpassive:true, skills:false, ca:true, mp:false, sspOn:false, crit:false, uMeta:me});
          out.awaken = [unitAwakenFloor(ue.id), pStat(che, 'awaken', true), be.cAtk, be.statKey];

          state.uSk = true; const mpOn = mpOf(1420000850, 1420000102, false, true, true, false, null);
          state.uSk = false; const mpOff = mpOf(1420000850, 1420000102, false, true, true, false, null); state.uSk = true;
          out.unitMp = [mpOn, mpOff];
          state.uSk = true; const rdOn = defenderSkills(1420000850, 1420000102, false, false, 'mid', true).redPct;
          state.uSk = false; const rdOff = defenderSkills(1420000850, 1420000102, false, false, 'mid', true).redPct; state.uSk = true;
          out.unitRed = [rdOn, rdOff];
          state.uSk = true; const moOn = unitPassiveMobPct(1175001050, 'mid', true, false);
          state.uSk = false; const moOff = unitPassiveMobPct(1175001050, 'mid', true, false); state.uSk = true;
          out.unitMob = [moOn, moOff];
          state.uSk = true; const v2a = defenderSkills(1175001050, 1125000102, false, false, 'mid', true);
          state.uSk = false; const v2b = defenderSkills(1175001050, 1125000102, false, false, 'mid', true); state.uSk = true;
          out.v2Attr = [!!(v2a.attrRed || []).some(x => (x.attrs || []).includes('光束') && x.v === 20), !!(v2b.attrRed || []).length];

          out.skillMp = [hasActiveMpSkill(1330000103, true), hasActiveMpSkill(1125000102, true)];
          out.autoSkillMp = resolveAutoVigor('skill_mp', 1420000850, 1330000103, true, false, true, true, false, null);
          out.autoNoMp = resolveAutoVigor('skill_mp', 1420000850, 1125000102, true, false, true, true, false, null);
          const pc1 = pilotCritInfo(1420000850, 1330001804, metaOf(1420000850), {passive:true, cpassive:true, skills:false, critSkill:true, condAll:true, first:false, pSpU:true, ussp:false});
          const pc2 = pilotCritInfo(1420000850, 1125000102, metaOf(1420000850), {passive:true, cpassive:true, skills:false, critSkill:true, condAll:true, first:false, pSpU:true, ussp:false});
          out.critSkill = [!!pc1.hasSkillCrit, !!pc2.hasSkillCrit];
          out.firstRegex = firstActOfRows([{name:'重爆击增幅 LV4', desc:''}], null, false, 0).k;
          return out;
        }""")
        print('[数据/公式]', json.dumps(r, ensure_ascii=False)[:500])
        assert r['hades'] == 40 and r['mapw'] == -20, r
        assert r['belliPower'] == 10 and r['basePowerPct'] == 10, r
        assert r['powerBoost'][1] > r['powerBoost'][0], r
        assert r['awaken'] == [900, 526, 1031, 'awaken'], r
        assert r['unitMp'][0] - r['unitMp'][1] == 3, r
        assert r['unitRed'][0] - r['unitRed'][1] == 15, r
        assert r['unitMob'][0] - r['unitMob'][1] == 10, r
        assert r['v2Attr'] == [True, False], r
        assert r['skillMp'] == [True, False], r
        assert r['autoSkillMp']['vigor'] == 'supercharged' and r['autoNoMp']['vigor'] != 'supercharged', r
        assert r['critSkill'] == [True, False], r
        assert r['firstRegex'] == 'crit', r

        # 计算页开关写回 state.team
        pg.evaluate("""() => { state.team.first=false; state.team.mp=false; state.team.ca=true; state.team.fdth=false;
          state.calc.first=false; state.calc.mp=false; state.calc.ca=true; state.calc.fdth=false;
          state.calc.unitId=null; state.calc.charId=null; setTab('calc'); }""")
        pg.wait_for_timeout(700)
        pg.evaluate("() => { const el=document.getElementById('ca'); if(el) el.click(); }"); pg.wait_for_timeout(500)
        assert pg.evaluate("() => ({c:state.calc.ca, t:state.team.ca})") == {'c': False, 't': False}
        pg.evaluate("() => { const el=document.getElementById('mp'); if(el) el.click(); }"); pg.wait_for_timeout(500)
        assert pg.evaluate("() => ({c:state.calc.mp, t:state.team.mp})") == {'c': True, 't': True}
        pg.evaluate("() => { const el=document.getElementById('cfirst'); if(el) el.click(); }"); pg.wait_for_timeout(500)
        assert pg.evaluate("() => !!document.getElementById('cfdth')")
        pg.evaluate("() => { const el=document.getElementById('cfdth'); if(el) el.click(); }"); pg.wait_for_timeout(500)
        assert pg.evaluate("() => ({c:state.calc.fdth, t:state.team.fdth})") == {'c': True, 't': True}

        # MAP 计算开关
        pg.evaluate("() => { state.calc.unitId=1420000850; state.calc.charId=1420000102; state.calc.first=false; state.calc.mapOnly=false; state.calc.skills=true; state.team.skills=true; state.team.first=false; setTab('calc'); }")
        pg.wait_for_timeout(2200)
        pg.evaluate("() => { const el=document.getElementById('cmaponly'); if(el) el.click(); }"); pg.wait_for_timeout(2200)
        assert pg.evaluate("() => state.calc.mapOnly") is True
        assert 'MAP 伤害' in pg.evaluate("() => document.body.innerText")

        # 当前靶列高亮 + 当前驾驶员名次: 避免把 10k 列当成 TOP10 的 20k 列
        pg.evaluate("() => { state.calc.unitId=1420000850; state.calc.charId=1420000102; state.calc.mapOnly=false; state.calc.tDef=20000; state.calc.skills=true; state.calc.ca=true; state.calc.mp=true; state.calc.first=false; state.team.tDef=20000; setTab('calc'); }")
        pg.wait_for_timeout(2200)
        hdr = pg.evaluate("() => [...document.querySelectorAll('table.ctable tr:first-child th')].map(th=>th.innerText.replace(/\\s+/g,' ').trim())")
        assert any('中防 20k' in h and '当前' in h for h in hdr), hdr
        cur = pg.evaluate("() => ([...document.querySelectorAll('div.subnote')].map(x=>x.innerText).find(t=>t.includes('当前驾驶员'))||'')")
        assert '当前驾驶员：贝利·杰纳姆' in cur and '靶 20k' in cur, cur
        ui = pg.evaluate("() => { const r=state._prRows.find(x=>x.id===1420000102); if(!r) return null; const tr=document.querySelector('tr[data-wid=\"'+r.weapon.id+'\"]'); if(!tr) return null; const cells=[...tr.querySelectorAll('td.v')]; return {dmg:r.dmg, hot:cells.map(c=>c.className), cells:cells.map(c=>c.innerText), cur:([...document.querySelectorAll('div.subnote')].map(x=>x.innerText).find(t=>t.includes('当前驾驶员'))||'')}; }")
        assert ui and 'hot' in ui['hot'][1], ui
        assert ui['cells'][1] == f"{ui['dmg']:,}", ui
        assert f"伤害 {ui['dmg']:,}" in ui['cur'], ui

        # 启动后不锁死: 静置 4s 仍能立即响应; 组队页返回占位后仍可切页
        pg2 = b.new_page(viewport={'width': 420, 'height': 900}); pg2.set_default_timeout(120000)
        pg2.on('pageerror', lambda e: errors.append(str(e)))
        pg2.goto(f'http://127.0.0.1:{PORT}/index.html'); pg2.wait_for_selector('#splash', state='hidden'); pg2.wait_for_timeout(4500)
        t = time.time(); assert pg2.evaluate("() => 1+1") == 2; assert time.time() - t < 3
        pg2.evaluate("() => document.querySelector('[data-tab=team]').click()"); pg2.wait_for_timeout(600)
        pg2.evaluate("() => document.querySelector('[data-tab=calc]').click()"); pg2.wait_for_timeout(600)
        assert pg2.evaluate("() => state.tab") == 'calc'
        assert not errors, errors
        print('=== test_v164 全部通过 ===')
        b.close()
finally:
    srv.terminate()
