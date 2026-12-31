# -*- coding: utf-8 -*-
"""v163 验证: 单位技能条件增伤（G-自我 完美背包 EX）与条件攻击%
① 1420000850 + 有基因认证系统标签的驾驶员 → 增伤 15%；无标签 → 0
② 1420000800 + 有标签 → 攻击力 +10%；无标签 → 0
③ weaponCalcBase: 机技开/关在有标签时 ee 差 15，无标签时相同
"""
import os, subprocess, time
from playwright.sync_api import sync_playwright
HERE = '/root/workspace/ggen_app'; PORT = 9213

srv = subprocess.Popen(['python3', '-m', 'http.server', str(PORT)], cwd=os.path.join(HERE, 'web'),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2); errors = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 420, 'height': 1000}); pg.set_default_timeout(180000)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_selector('#splash', state='hidden'); pg.wait_for_timeout(900)
        r = pg.evaluate("""() => {
          const u = metaOf(1420000850), u2 = metaOf(1420000800);
          const w = q1('SELECT * FROM weapons WHERE unit_id=1420000850 AND type<>3 ORDER BY power DESC LIMIT 1');
          const cBonus = {dmg:0,melee:0,ranged:0,awaken:0,atk:0};
          const calc = pid => { const ch = q1('SELECT * FROM characters WHERE id=?', [pid]);
            const o = {u:q1('SELECT * FROM units WHERE id=1420000850'),ch,w,first:false,pSpU:true,fdth:false,mp0:0,cBonus,
              vigor:'mid',uSk:true,passive:true,cpassive:true,skills:true,ca:true,mp:false,sspOn:false,crit:false,uMeta:u};
            const on = weaponCalcBase(o); o.uSk = false; const off = weaponCalcBase(o);
            return {eeOn:on.ee, eeOff:off.ee}; };
          return {exTag:unitSkillDmgPct(1420000850,1420000102,u), exNo:unitSkillDmgPct(1420000850,1001000100,u),
                  atkTag:unitSkillAtkPct(1420000800,1420000102,u2), atkNo:unitSkillAtkPct(1420000800,1001000100,u2),
                  dmgTag:calc(1420000102), dmgNo:calc(1001000100)};
        }""")
        print('[① 条件增伤]', r['exTag'], r['exNo'])
        assert r['exTag'] == 15 and r['exNo'] == 0, r
        print('[② 条件攻击]', r['atkTag'], r['atkNo'])
        assert r['atkTag'] == 10 and r['atkNo'] == 0, r
        print('[③ 机技开关]', r['dmgTag'], r['dmgNo'])
        assert r['dmgTag']['eeOn'] - r['dmgTag']['eeOff'] == 15, r['dmgTag']
        assert r['dmgTag']['eeOff'] == 0 and r['dmgNo']['eeOn'] == r['dmgNo']['eeOff'] == 0, r['dmgNo']
        assert not errors, errors
        print('=== test_v163 全部通过 ===')
        b.close()
finally:
    srv.terminate()
