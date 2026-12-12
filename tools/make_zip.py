# -*- coding: utf-8 -*-
"""打包提交 zip：游戏 + 设计文档 + 运行视频 + 课堂分享。"""
import os
import shutil
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE = os.path.join(ROOT, "_submit_stage_%d" % os.getpid())
ZIP = os.path.join(ROOT, "塔防俄罗斯方块-提交包.zip")

# 要打进包里的东西
ITEMS = [
    "main.py", "bootstrap.py", "setup_env.py", "physics_demo.py",
    "requirements.txt", "requirements-dev.txt", "启动游戏.bat",
    "README.md", "规则说明书.md", "使用说明.md",
    "设计文档.docx", "课堂分享.pptx", "运行视频.mp4",
    "game", "tools", "music_user", "screenshots", "archive",
]

# 不要的（缓存、个人配置、运行时产物）
SKIP_DIRS = {"__pycache__", ".venv", ".git"}
SKIP_FILES = {"settings.cfg", "audio_device.cfg", "crash.log",
              "audio_status.log", "audio_device.cfg", "run_out.log", "run_err.log"}

if os.path.exists(STAGE):
    shutil.rmtree(STAGE, ignore_errors=True)
os.makedirs(STAGE, exist_ok=True)

for name in ITEMS:
    src = os.path.join(ROOT, name)
    if not os.path.exists(src):
        print(f"[跳过] {name} 不存在")
        continue
    dst = os.path.join(STAGE, name)
    if os.path.isdir(src):
        shutil.copytree(src, dst,
                        ignore=shutil.ignore_patterns(*SKIP_DIRS, *SKIP_FILES))
    else:
        shutil.copy2(src, dst)

# 包内说明
readme = os.path.join(STAGE, "提交说明.txt")
with open(readme, "w", encoding="utf-8") as f:
    f.write("""塔防俄罗斯方块 —— 课程作业提交包
=====================================

【怎么运行】
  双击「启动游戏.bat」。
  首次运行会自动创建虚拟环境并安装 pygame（需要 Python 3.10~3.13）。
  也可以手动：
      python setup_env.py
      .venv\\Scripts\\python main.py

【包里有什么】
  启动游戏.bat / setup_env.py / bootstrap.py / main.py   游戏入口
  game\\                    全部游戏代码（配置、方块、棋盘、战斗、绘制、音频、音乐）
  tools\\                   自检脚本、机器人试玩、性能压测、视频录制等工具
  music_user\\              5 首背景音乐
  screenshots\\             文档与 PPT 用到的截图
  设计文档.docx             设计文档（14 页）
  课堂分享.pptx             课堂分享幻灯片（13 页）
  运行视频.mp4              功能演示视频（99 秒）
  规则说明书.md             完整规则与公式
  使用说明.md               运行、操作与排错
  README.md                 项目总览
  archive\\                 开发过程中的草稿（不属于提交物）

【操作】
  1/2/3 购买方块    ← → 移动    ↑ 旋转    ↓ 加速    空格 落底
  ESC 暂停（可拖音量滑条）      F1 静音    F2 切换音频设备
  标题页：← → 选难度，↑ ↓ 选模式；空格/回车开始

【自检】
  .venv\\Scripts\\python.exe tools\\smoke_test.py
  全部 8 套自检共 84 项断言，详见 README。

【音乐声明】
  音乐无授权转载，如有侵权立马删除！
""")

# 压缩
count = 0
size = 0
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for base, dirs, files in os.walk(STAGE):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in sorted(files):
            if fn in SKIP_FILES:
                continue
            full = os.path.join(base, fn)
            rel = os.path.relpath(full, STAGE)
            z.write(full, rel)
            count += 1
            size += os.path.getsize(full)

try:
    shutil.rmtree(STAGE, ignore_errors=True)
except Exception:
    pass
print(f"文件 {count} 个，原始 {size/1024/1024:.1f} MB → zip {os.path.getsize(ZIP)/1024/1024:.1f} MB")
print("写出", ZIP)
