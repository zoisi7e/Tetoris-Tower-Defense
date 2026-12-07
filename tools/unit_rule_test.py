# -*- coding: utf-8 -*-
"""核心规则自检：一块方块 = 一座塔（只有小人那格开火 / 进核心）。"""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame  # noqa: E402

from game import config as C, pieces  # noqa: E402
from game.combat import Monster  # noqa: E402
from main import Game  # noqa: E402

O = ((0, 0), (1, 0), (0, 1), (1, 1))
I4 = ((0, 0), (1, 0), (2, 0), (3, 0))
ok = []


def check(name, cond, extra=""):
    ok.append(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"  {extra}" if extra else ""))


def fresh():
    g = Game(seed=1)
    g.start_game()
    g.gold = 9999
    g.piece = None
    g.phase = "pick"
    return g


def put_target(g, x=20.0):
    m = Monster("walk", x, float(C.MARCH_ROW))
    m.hp = m.max_hp = 100000
    g.combat.monsters = [m]
    g.combat.state = "wave"
    g.combat.wave = 3
    return m


print("=== 1. 一块 4 格方块：所有光束都从“小人格”发出 ===")
g = fresh()
g.board.place(pieces.Piece("O", O, "rifle", star=1), 18, C.PLATFORM_ROW - 1)
unit = g.board.blocks[(18, C.PLATFORM_ROW - 1)]["unit"]
put_target(g)
g.combat.beams.clear()
for _ in range(90):
    g.combat._tick_towers(1 / 60)
xs = {round(b[0] - 0.5) for b in g.combat.beams}
check("有开火", len(g.combat.beams) > 0, f"光束 {len(g.combat.beams)} 道")
check("光束起点都等于小人格", xs == {unit[0]}, f"起点 x 集合 {xs}，小人格 {unit}")

print("=== 2. 4 格方块的输出 = 4 座单格塔（射速 ×4）===")
g = fresh()
g.board.place(pieces.Piece("O", O, "rifle", star=1), 18, C.PLATFORM_ROW - 1)
m = put_target(g)
start = m.hp
for _ in range(60 * 6):          # 6 秒，只走 update（内部会调 _tick_towers）
    g.combat.update(1 / 60)
dmg = start - m.hp
st = C.TOWER["rifle"]
expect = st["damage"] * 4 * (6 / st["cooldown"])
check("伤害接近 4 倍单塔输出", 0.6 * expect < dmg < 1.4 * expect,
      f"实际 {dmg:.0f} / 期望 {expect:.0f}")

print("=== 3. 小人被消掉的残块不再开火 ===")
g = fresh()
for k in range(6):
    g.board.place(pieces.Piece("O", O, "rifle", star=1), C.PLATFORM_X0 + k * 2,
                  C.PLATFORM_ROW - 1)
first_pid = g.board.blocks[(C.PLATFORM_X0, C.PLATFORM_ROW - 1)]["pid"]
dead_x = C.PLATFORM_X0
for (x, y), info in list(g.board.blocks.items()):
    if info["pid"] == first_pid:
        info["dead"] = True
put_target(g)
g.combat.beams.clear()
for _ in range(90):
    g.combat._tick_towers(1 / 60)
fired_from_dead = any(abs(b[0] - 0.5 - dead_x) < 0.6 for b in g.combat.beams)
check("残块没有产生光束", not fired_from_dead,
      f"光束 {len(g.combat.beams)} 道，起点 {sorted({round(b[0]-0.5) for b in g.combat.beams})}")

print("=== 4. 消行只吸收“小人还在”的整座塔 ===")
g = fresh()
for k in range(6):               # 铺满 14~25
    g.board.place(pieces.Piece("O", O, "rifle", star=2), C.PLATFORM_X0 + k * 2,
                  C.PLATFORM_ROW - 1)
first_pid = g.board.blocks[(C.PLATFORM_X0, C.PLATFORM_ROW - 1)]["pid"]
for (x, y), info in list(g.board.blocks.items()):
    if info["pid"] == first_pid:
        info["dead"] = True
p = pieces.Piece("I", pieces.rotate_cells(I4, True), "rifle", star=2)
p.x, p.y = C.BUILD_X1, C.PLATFORM_ROW - 9
g.piece = p
g.phase = "fall"
g.piece_cost = 0
for _ in range(12):
    g.update(1 / 60)
g.hard_drop()
total = sum(t["count"] for t in g.combat.core_turrets)
check("消行成功", g.combat.clears == 1, f"clears={g.combat.clears}")
# 5 块活着的小人都在被消的那一行 → 5 × 4 = 20 座；残块和竖 I 的小人不在该行
check("只算 5 座整塔（残块不复活）", total == 20, f"核心塔计数 {total}")

print("=== 5. 合并计数 ===")
g = fresh()
for k in range(4):
    g.board.place(pieces.Piece("O", O, "tesla", star=3), C.PLATFORM_X0 + k * 2,
                  C.PLATFORM_ROW - 1)
for (x, y), info in list(g.board.blocks.items()):
    if info.get("unit") == (x, y):
        g.combat.absorb(info)
check("4 块合成 1 组", len(g.combat.core_turrets) == 1,
      f"组数 {len(g.combat.core_turrets)}")
check("计数是 16 座", g.combat.core_turrets[0]["count"] == 16,
      f"count={g.combat.core_turrets[0]['count']}")

print("=== 6. 星级仍然生效 ===")
g = fresh()
g.board.place(pieces.Piece("O", O, "rifle", star=1), 18, C.PLATFORM_ROW - 1)
_, cd1, dmg1 = g.combat._tower_stats(g.board.blocks[(18, C.PLATFORM_ROW - 1)])
g2 = fresh()
g2.board.place(pieces.Piece("O", O, "rifle", star=3), 18, C.PLATFORM_ROW - 1)
_, cd3, dmg3 = g2.combat._tower_stats(
    g2.board.blocks[(18, C.PLATFORM_ROW - 1)])
check("3 星伤害更高、冷却更短", dmg3 > dmg1 and cd3 < cd1,
      f"{dmg1:.1f}@{cd1:.2f}s -> {dmg3:.1f}@{cd3:.2f}s")

print("\n结果：%d/%d 通过" % (sum(ok), len(ok)))
sys.exit(0 if all(ok) else 1)
