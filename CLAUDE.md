# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概况

Python 项目，用于开发带 GUI 的小工具集。根目录下的每个子目录（如 `QuickPaste/`）对应一个独立的小工具。

## 技术栈

- **语言**: Python 3.x
- 推荐 GUI 框架: PySide6 / PyQt6（复杂工具）、tkinter（简单工具，标准库自带）
- 包管理: 推荐使用 `uv`，兼容 `pip`

## 常用命令

```bash
# 运行某个工具（以 QuickPaste 为例）
python QuickPaste/main.py

# 安装依赖
uv pip install -r requirements.txt

# 类型检查
mypy .

# 代码检查
ruff check .
```
