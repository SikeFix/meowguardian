#!/usr/bin/env python3
"""喵星守卫 App Store 产品页「标题」(3840x1646) 与「搜索结果」(3840x2560) 素材。

raw/bg-wide.png、raw/bg-search.png 是 Codex 生成的无文字背景（提示词见 prompts.txt），
raw/shots/<语言>/ 是现有商店截图，raw/icon.png 是图标。输出到 out/。

    python3 compose_store_art.py
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine

CONFIG = {"layout": "watch3", "picks": {"header": [2, 3, 1], "search": [2, 3, 4]}, "vignette": 80}

if __name__ == "__main__":
    print(engine.render(CONFIG, HERE))
