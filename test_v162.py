# -*- coding: utf-8 -*-
"""v162 验证: 主数据条件占位符解析（【条件1】/【条件2】）不再残留"""
import sqlite3

DB = '/root/workspace/ggen_app/data/ggen.db'
c = sqlite3.connect(DB)
errs = []

def check(name, cond, extra=''):
    print(('[OK] ' if cond else '[FAIL] ') + name + ((' :: ' + str(extra)) if extra and not cond else ''))
    if not cond: errs.append(name)

for tbl in ('unit_abilities', 'char_abilities', 'char_skills', 'char_skills_sp', 'unit_skills'):
    n = sum(1 for (tj,) in c.execute(f'SELECT traits_json FROM {tbl}')
            if tj and ('【条件1】' in tj or '【条件2】' in tj or '【條件1】' in tj or '【條件2】' in tj))
    check(f'{tbl} 无占位符', n == 0, n)

row = c.execute("SELECT traits_json FROM unit_abilities WHERE unit_id=1125004601 AND ability_id=1019402").fetchone()
check('独角兽(发光结晶) LV2 条件文本', row and '【重击】' in row[0] and '【电光石火】' in row[0], row and row[0][:200])

for uid in (1125004600, 1125004601, 1125004602):
    r = c.execute("SELECT params_json FROM features WHERE target_type='unit' AND target_id=? AND feature='ally_buff_self'", (uid,)).fetchone()
    check(f'unit {uid} ally_buff_self 条件文本', r and '【条件1】' not in r[0] and '【条件2】' not in r[0] and '【重击】' in r[0], r and r[0][:160])

r = c.execute("SELECT traits_json FROM char_abilities WHERE char_id=1300001802 AND ability_id=2033201").fetchone()
check('劳·鲁·克鲁泽 条件文本', r and '【SEED系列】' in r[0] and '【扎夫特】' in r[0], r and r[0][:200])
r = c.execute("SELECT traits_json FROM char_abilities WHERE char_id=1400000100 AND ability_id=2023601").fetchone()
check('AGE 角色条件文本', r and '【AGE系统】' in r[0] and '【地球联邦军（AGE）】' in r[0], r and r[0][:200])

nu = sum(1 for (tj,) in c.execute('SELECT traits_json FROM unit_abilities') if tj and '"granted_trait_set": [' in tj)
nc = sum(1 for (tj,) in c.execute('SELECT traits_json FROM char_abilities') if tj and '"granted_trait_set": [' in tj)
check('granted_trait_set 已恢复', nu > 0 and nc > 0, (nu, nc))

assert not errs, errs
print('=== test_v162 全部通过 ===')
