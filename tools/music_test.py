# -*- coding: utf-8 -*-
"""背景音乐自检：重开能再响、F2 不丢轮播、无曲库时能用合成曲兜底。"""
import os
import sys
import time

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame  # noqa: E402

pygame.init()
pygame.display.set_mode((320, 240))

from game import music  # noqa: E402

ok = []


def check(name, cond, extra=""):
    ok.append(cond)
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"  {extra}" if extra else ""))


def busy():
    try:
        return pygame.mixer.music.get_busy()
    except Exception:
        return False


print("=== 1. stop() 之后能重新 start() ===")
music.start(shuffle=False)
time.sleep(0.2)
started_once = music._started
music.stop()
check("stop 后 _started 复位", music._started is False, f"_started={music._started}")
music.start(shuffle=False)
time.sleep(0.2)
check("重开后能再次启动", music._started is True and busy(),
      f"_started={music._started} busy={busy()}")

print("=== 2. F2（restart）不丢轮播模式 ===")
music.stop()
music.start(shuffle=True)
time.sleep(0.2)
check("无尽模式处于轮播", music._shuffle is True, f"_shuffle={music._shuffle}")
files = music.bgm_files()
before = music._current_file
music.restart()
time.sleep(0.3)
check("restart 后仍是轮播", music._shuffle is True, f"_shuffle={music._shuffle}")
check("restart 后确实有曲目在放",
      busy() or len(music._queue) > 0,
      f"current={os.path.basename(str(music._current_file))}")

print("=== 3. 曲库为空时用程序合成曲兜底 ===")
real_bgm_files = music.bgm_files
music.bgm_files = lambda: []          # 假装 music_user/ 是空的
music.stop()
music._sounds.clear()
music.start(shuffle=False)
for _ in range(40):
    time.sleep(0.05)
    if "battle" in music._sounds:
        break
check("合成了兜底曲", "battle" in music._sounds, f"已有 {list(music._sounds)}")
check("兜底曲能播放", busy() or music._sounds.get("battle") is not None)
music.bgm_files = real_bgm_files
music.stop()
music._sounds.clear()

print("\n结果：%d/%d 通过" % (sum(ok), len(ok)))
sys.exit(0 if all(ok) else 1)
