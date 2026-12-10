# -*- coding: utf-8 -*-
"""重拍三张过时截图：高塔装甲怪、七塔齐射、商店高星（含正确价格）。"""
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


def base(seed, endless=False):
    g = Game(seed=seed)
    g.endless = endless
    g.start_game()
    g.gold = 9999
    g.piece = None
    g.phase = "pick"
    return g


def spawn(g, kind, xs, hp=6000):
    for x in xs:
        m = Monster(kind, float(x), float(C.MARCH_ROW))
        m.hp = m.max_hp = hp
        g.combat.monsters.append(m)


# ---------- 1) 高塔 + 装甲怪（相机缩放） ----------
g = base(31)
g.combat.skip_to(10, prep=40.0)
kinds = ["rifle", "frost", "sniper", "tesla"]
for k in range(14):
    g.board.place(pieces.Piece("O", O, kinds[k % 4], star=4),
                  C.PLATFORM_X0 + 2 + (k % 3) * 3, C.PLATFORM_ROW - 1 - k)
g.combat.state = "wave"
g.combat.wave = 10
g.combat.wave_timer = 40.0
spawn(g, "armor", [8, 10, 30], 9000)
for _ in range(90):
    g.update(1 / 60)
g.draw()
pygame.image.save(g.screen, os.path.join("screenshots", "shot_24_armor.png"))
print("shot_24_armor.png")

# ---------- 2) 七种塔同时开火 ----------
g = base(32)
g.combat.skip_to(6, prep=6.0)
kinds = ["rifle", "flamer", "frost", "tesla", "sniper", "catapult", "heal"]
for i, kind in enumerate(kinds):
    g.board.place(pieces.Piece("O", O, kind, star=5),
                  C.PLATFORM_X0 + i * 2, C.PLATFORM_ROW - 1)
g.combat.state = "wave"
g.combat.wave = 6
g.combat.wave_timer = 40.0
spawn(g, "walk", [8, 9, 11], 3000)
spawn(g, "fly", [30, 32], 3000)
spawn(g, "armor", [26, 28], 6000)
for i in range(70):
    if i % 12 == 0:
        spawn(g, "walk", [7 + (i // 12) % 3], 3000)
    g.update(1 / 60)
g.draw()
pygame.image.save(g.screen, os.path.join("screenshots", "shot_35_attacks.png"))
print("shot_35_attacks.png")

# ---------- 3) 商店高星（价格随星级上浮） ----------
g = base(33, endless=True)
g.combat.wave = 25
g.choices = [g._random_choice() for _ in range(3)]
# 保证至少有一张 ★3，方便展示徽章与价格
g.choices[0]["piece"].star = 3
g.choices[0]["cost"] = int(round(C.COST[g.choices[0]["piece"].kind]
                                 * C.SHOP_STAR_PRICE[2] / 5) * 5)
g.choices[1]["piece"].star = 2
g.choices[1]["cost"] = int(round(C.COST[g.choices[1]["piece"].kind]
                                 * C.SHOP_STAR_PRICE[1] / 5) * 5)
g.update(1 / 60)
g.draw()
pygame.image.save(g.screen, os.path.join("screenshots", "shot_45_shop_star.png"))
print("shot_45_shop_star.png")
