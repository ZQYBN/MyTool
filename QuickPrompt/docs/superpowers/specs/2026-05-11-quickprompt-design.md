# QuickPrompt 设计文档

## 概述

QuickPrompt 是一个 Windows 下的提示词模板管理工具。用户预定义含 `{{slotname}}` 插槽的提示词模板，通过全局热键唤出界面，选择模板并填充插槽后，一键粘贴到当前光标位置。支持 AI 自动填充插槽值。

## 技术栈

- Python 3.x
- PySide6 — GUI、系统托盘、剪贴板
- `keyboard` 库 — 全局热键（Windows 底层 hook，PySide6 自身不支持系统级全局热键）
- `pystray` — 托盘图标（PySide6 的 QSystemTrayIcon 备选，跨进程稳定性更好）
- SQLite — 数据持久化
- OpenAI-compatible API — AI 插槽填充

## 架构

```
QuickPrompt/
├── main.py                    # 入口：启动托盘、注册热键
├── core/
│   ├── db.py                  # SQLite 连接池、建表、迁移
│   ├── template_manager.py    # 模板 CRUD、排序查询
│   ├── paste_engine.py        # 剪贴板 + 键盘模拟
│   ├── ai_filler.py           # OpenAI API 调用
│   └── hotkey_manager.py      # 全局热键注册与冲突检测
├── ui/
│   ├── tray_icon.py           # 系统托盘 + 右键菜单
│   ├── main_window.py         # 主界面容器（左右分栏 + 标题栏）
│   ├── template_list.py       # 左侧模板列表（搜索 + 排序）
│   ├── slot_editor.py         # 右侧插槽配置面板 + AI 触发
│   ├── preview_panel.py       # 实时预览面板
│   ├── template_dialog.py     # 新增/编辑模板弹窗
│   ├── settings_dialog.py     # 设置弹窗（通用设置 + AI 配置）
│   └── ai_fill_dialog.py      # Alt+Q AI 意图填充弹窗
├── assets/
│   └── icons/                 # Lucide SVG 图标文件
├── data/
│   └── quickprompt.db         # SQLite 数据库文件
└── requirements.txt
```

## 数据模型

```sql
-- 提示词模板
CREATE TABLE templates (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    main_title  TEXT NOT NULL,
    abstract    TEXT DEFAULT '',
    content     TEXT NOT NULL,
    category    TEXT DEFAULT '',
    use_count   INTEGER DEFAULT 0,
    created_at  TEXT DEFAULT (datetime('now','localtime')),
    updated_at  TEXT DEFAULT (datetime('now','localtime'))
);

-- 插槽定义（从 content 解析 {{slotname}} 自动生成，允许手动补充）
CREATE TABLE slots (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    template_id    INTEGER REFERENCES templates(id) ON DELETE CASCADE,
    slot_name      TEXT NOT NULL,
    default_value  TEXT DEFAULT '',
    ai_enabled     INTEGER DEFAULT 0,
    sort_order     INTEGER DEFAULT 0
);

-- AI 配置（单行，id 恒为 1）
CREATE TABLE ai_config (
    id        INTEGER PRIMARY KEY AUTOINCREMENT DEFAULT 1,
    base_url  TEXT NOT NULL DEFAULT 'https://api.deepseek.com',
    api_key   TEXT NOT NULL DEFAULT '',
    model     TEXT NOT NULL DEFAULT 'deepseek-v4-flash'
);

-- 应用配置（key-value）
CREATE TABLE app_config (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
-- 存储键: window_width, window_height, window_x, window_y,
--        always_on_top, default_enter, hotkey, auto_start
```

**排序查询：**

```sql
-- 热度排序
SELECT * FROM templates ORDER BY use_count DESC;
-- 最近使用
SELECT * FROM templates ORDER BY updated_at DESC;
-- 拼音首字母（在 Python 层用 pypinyin 排序）
```

---

## UI Design Tokens

### 色彩体系

深色模式专业工具风格。

| Token | 色值 | 用途 |
|-------|------|------|
| `--bg-primary` | `#1E1E2E` | 主背景（窗口、面板） |
| `--bg-secondary` | `#252536` | 次级背景（卡片、输入框） |
| `--bg-tertiary` | `#2D2D44` | 三级背景（hover、选中行） |
| `--bg-elevated` | `#333350` | 浮层背景（弹窗、菜单） |
| `--border-default` | `#3A3A55` | 默认边框、分割线 |
| `--border-focus` | `#7C7CFF` | 焦点边框 |
| `--text-primary` | `#E4E4F0` | 主文本 |
| `--text-secondary` | `#A0A0BB` | 次要文本（摘要、提示） |
| `--text-muted` | `#6B6B88` | 弱化文本（占位符、分类标签） |
| `--accent-primary` | `#7C7CFF` | 主强调色（按钮、选中态、链接） |
| `--accent-hover` | `#9696FF` | 悬停态 |
| `--accent-pressed` | `#6060DD` | 按下态 |
| `--success` | `#4ADE80` | 成功 / 已填充槽高亮色 |
| `--success-bg` | `rgba(74,222,128,0.12)` | 已填充插槽背景 |
| `--warning` | `#FBBF24` | 警告 / 未填充槽高亮色 |
| `--warning-bg` | `rgba(251,191,36,0.12)` | 未填充插槽背景 |
| `--danger` | `#F87171` | 危险操作（删除按钮） |
| `--danger-hover` | `#FCA5A5` | 危险悬停 |

对比度：`#E4E4F0` 在 `#1E1E2E` 上 ≈ 9.2:1（AAA），`#A0A0BB` ≈ 4.8:1（AA）。

### 间距系统

基于 4px 网格。

| Token | 值 | 用途 |
|-------|----|------|
| `--space-xs` | 4px | 图标与文字间距、紧凑区内边距 |
| `--space-sm` | 8px | 列表项内边距、slot 输入框间距 |
| `--space-md` | 12px | 组件内边距 |
| `--space-lg` | 16px | 面板内边距 |
| `--space-xl` | 24px | 分栏间距、组间距 |
| `--space-2xl` | 32px | 页面级外边距 |

### 圆角

| Token | 值 | 用途 |
|-------|----|------|
| `--radius-sm` | 4px | 输入框、按钮、标签 |
| `--radius-md` | 6px | 卡片、面板、列表项 |
| `--radius-lg` | 10px | 弹窗、菜单 |

### 字体

桌面应用使用系统字体栈。

| Token | 值 |
|-------|----|
| Font family | `Segoe UI`, system-ui, sans-serif |
| `--text-xs` | 11px — 标签、分类、快捷键提示 |
| `--text-sm` | 12px — 摘要、次要信息 |
| `--text-base` | 13px — 正文、列表项、输入框 |
| `--text-lg` | 15px — 标题、面板标题 |
| `--text-xl` | 18px — 弹窗标题 |
| Line height | 1.5（正文）、1.3（标题） |
| Font weight | 400 正文、500 列表标题、600 面板标题、700 数字 |

### 阴影

仅用于浮层层级区分，克制使用。

| Token | 值 | 用途 |
|-------|----|------|
| `--shadow-popup` | `0 4px 12px rgba(0,0,0,0.4)` | 弹窗、下拉菜单 |
| `--shadow-card` | `0 1px 3px rgba(0,0,0,0.3)` | 面板、卡片 |

### 图标

使用 Lucide（MIT License）SVG 图标，统一 stroke-width: 1.5px。16px（内联）/ 20px（按钮）。

| 用途 | Lucide 名称 |
|------|------------|
| 托盘 | `zap` |
| 搜索 | `search` |
| Pin 置顶 | `pin` |
| AI 填充 | `bot` |
| 设置 | `settings` |
| 新增 | `plus` |
| 复制 | `copy` |
| 删除 | `trash-2` |
| 粘贴 | `clipboard-paste` |
| 关闭 | `x` |
| 最小化 | `minus` |
| 已填充指示 | `check` |

**约束：禁止在 UI 任何位置使用 emoji。**

---

## 窗口规格

| 属性 | 值 |
|------|----|
| 默认宽度 | 780px |
| 默认高度 | 480px |
| 最小宽度 | 560px |
| 最小高度 | 360px |
| 默认位置 | 屏幕居中偏上（`y = screen_height * 0.3`） |
| 尺寸/位置记忆 | 关闭时写入 `app_config`，启动时恢复 |

### 标题栏

```
┌──────────────────────────────────────────────────┐
│  ⚡ QuickPrompt                📌  ─  ✕        │
│                                pin  min  close   │
└──────────────────────────────────────────────────┘
```

| 按钮 | 行为 |
|------|------|
| 📌 Pin | 切换 `WindowStaysOnTopHint`，激活时高亮 `--accent-primary`，未激活时 `--text-muted`。hover tooltip: "置顶显示"/"取消置顶" |
| ─ 最小化 | 隐藏到托盘 |
| ✕ 关闭 | 隐藏到托盘（不退出程序） |

Pin 状态持久化到 `app_config.always_on_top`。

---

## UI 设计

### 主界面（左右分栏）

```
┌──────────────────────────────┬─────────────────────────────────────┐
│  search 搜索模板...    Ctrl+K│                                     │
├──────────────────────────────┤                                     │
│ 模板列表                     │  【收到请回复】                       │
│                              │  摘要：用简洁礼貌的语气催促对方回复     │
│ ┌────────────────────────┐  │                                     │
│ │ 收到请回复        ⭐ 3  │  │  对方名称: [张三_____________]  bot │
│ │ 催促对方回复进度...     │  │  事项内容: [提交财务报告_____]  bot │
│ ├────────────────────────┤  │  截止时间: [本周五___________]  bot │
│ │ 已完成，请查收    ⭐12  │  │                                     │
│ │ 通知对方任务已完成...   │  │  [bot  Alt+Q  AI批量填充]    settings│
│ ├────────────────────────┤  │                                     │
│ │ 好的，我确认一下        │  │  ┌─ 预览 ────────────────────┐      │
│ │ 需要核实细节时的标...   │  │  │ 您好张三，               │      │
│ └────────────────────────┘  │  │ 关于提交财务报告的进展，  │      │
│                              │  │ 请您在本周五之前尽快回复，│      │
│ 排序: 热度 ↓ | 最近 | 拼音   │  │ 谢谢！                   │      │
│                              │  └──────────────────────────┘      │
│ [+plus]  [copy]  [trash-2]   │                                     │
│                              │  [✓] 默认Enter  [clipboard 粘贴]   │
└──────────────────────────────┴─────────────────────────────────────┘
```

### 模板列表交互

| 操作 | 行为 |
|------|------|
| `↑↓` | 移动高亮选中行 |
| `Enter` | 见「Enter 粘贴状态机」 |
| `Esc` | 隐藏窗口 |
| `Ctrl+K` / `Ctrl+F` | 聚焦搜索栏 |
| `Ctrl+N` | 新增模板 |
| `Ctrl+D` | 复制选中模板 |
| `Delete` | 删除选中模板（弹出确认） |
| 双击模板 | 打开编辑弹窗 |
| 右键模板 | 上下文菜单：编辑 / 复制 / 删除 |

**搜索：** 模糊匹配标题 + 摘要，debounce 150ms 实时过滤，匹配文本加粗高亮。空结果时显示「未找到匹配模板，按 Enter 创建」。

**排序栏：** 三个可点击 label（热度 ↓ / 最近 / 拼音），当前选中项高亮 `--accent-primary`。点击即切换，SQL 层重查。

**选中态：** `--bg-tertiary` 背景 + 左侧 2px `--accent-primary` 指示条。hover 行半透明弱一级。

### Enter 粘贴状态机

```
                      模板选中
                         │
                         ▼
              ┌──────────────────┐
              │ 模板有 {{slot}}？  │
              └──────┬───────────┘
                     │
          ┌──────────┴──────────┐
          │ 无 slot              │ 有 slot
          ▼                      ▼
   ┌──────────┐          ┌──────────────┐
   │ 直接粘贴  │          │ 聚焦第1个slot │
   │ Ctrl+V   │          │ 输入框高亮    │
   │ (+Enter) │          └──────┬───────┘
   └──────────┘                 │
                      ┌────────┴────────┐
                      │                  │
                  用户填了内容          用户不填，直接 Enter
                      │                  │
                      ▼                  ▼
              ┌──────────────┐   ┌──────────────┐
              │ 填入槽值      │   │ 保持槽为空    │
              │ 跳到下一个slot │   │ 跳到下一个slot │
              └──────┬───────┘   └──────┬───────┘
                     │                  │
                     └────────┬─────────┘
                              │
                    还有更多 slot？
                     ┌────┴────┐
                     │ 是       │ 否（最后一个slot完成）
                     ▼          ▼
              回到编辑 loop    ┌──────────┐
                              │ 执行粘贴  │
                              └──────────┘
```

**双击 Enter（<300ms）：** 在任意 slot 编辑位置，忽略所有剩余 slot，直接粘贴。

**Shift+Tab：** 回到上一个 slot 输入框。

### 预览面板

预览内容为 content 用当前插槽值做 `str.replace('{{slotname}}', value)` 替换后的结果。

**更新时机：**
- 选中模板切换时
- 任一插槽输入框值变化时（debounce 100ms）
- AI 填充完成后

**插槽可视化高亮：**

| 状态 | 渲染 |
|------|------|
| 已填充 slot | 浅绿底 `--success-bg` + 下划线，可点击 |
| 未填充 slot | 浅黄底 `--warning-bg` + 闪烁圆点提示 |

**交互细节：**

| 操作 | 行为 |
|------|------|
| 点击预览中的高亮插槽 | 光标跳转到对应输入框 |
| 鼠标悬停已填充区 | tooltip: `槽名: 当前值` |
| 鼠标悬停未填充区 | tooltip: `槽名: 未填写，回车可跳过` |

**粘贴按钮状态：**

| 条件 | 状态 |
|------|------|
| 所有 slot 已填 | 正常可点击 |
| 存在未填 slot | 仍可点击，按钮旁显示黄色圆点提示「还有 N 个槽未填」 |

### 模板编辑弹窗

双击模板或点击「+ 新增模板」弹出：

```
┌──────────────────────────────────┐
│  编辑模板                       x │
├──────────────────────────────────┤
│  标题: [收到请回复___________]   │
│  摘要: [礼貌催促对方回复_____]   │
│  分类: [工作邮件_____________]   │
│                                  │
│  正文:                           │
│ ┌────────────────────────────┐  │
│ │ 您好{{对方名称}}：          │  │
│ │                            │  │
│ │ 关于{{事项内容}}的进展，    │  │
│ │ 请您尽快回复……              │  │
│ │                            │  │
│ └────────────────────────────┘  │
│                                  │
│  用 {{插槽名}} 定义插槽          │
│                                  │
│          [保存]  [取消]          │
└──────────────────────────────────┘
```

- 「复制」按钮：创建模板副本（slots 一并复制，use_count 归零）
- 保存时自动从 content 解析 `{{...}}` 占位符，增量同步到 slots 表

### AI 意图填充弹窗（Alt+Q）

```
选中模板 → Alt+Q
         │
         ▼
┌─────────────────────────────┐
│  AI 智能填充               x │
├─────────────────────────────┤
│                             │
│  模板: 收到请回复            │
│  插槽: [对方名称] [事项] [时间]│
│                             │
│  请描述你本次想要的内容：     │
│ ┌─────────────────────────┐ │
│ │ 催张三提交财务报告       │ │
│ │ 截止时间是本周五         │ │
│ └─────────────────────────┘ │
│                             │
│  用自然语言描述大意即可      │
│                             │
│  [bot 填充]  [取消]         │
└─────────────────────────────┘
         │
         ▼ AI 返回
┌─────────────────────────────┐
│  AI 解析结果:               │
│  对方名称: 张三         ✓   │
│  事项:     提交财务报告 ✓   │
│  时间:     本周五       ✓   │
│  抄送人:   (留空)       —   │
│  备注:     (留空)       —   │
│                             │
│  [应用]  [修改]  [取消]     │
└─────────────────────────────┘
```

**✓** = AI 已填充，**—** = AI 主动留空（语义不相关）。用户可手动补充留空槽。

**API 调用：**
- System prompt: "你是一个插槽填充助手。根据模板和用户意图返回 JSON。只填充与用户意图有明确语义关联的 slot。无关联的 slot 返回空字符串 ""。不要推测、不要编造。宁缺毋滥。"
- 用户消息: "模板: {content}\n插槽: [{slot1}, {slot2}, ...]\n用户意图: {用户输入}"
- 期望返回: `{"slot_name": "value", ...}`

### 设置弹窗

托盘右键菜单 → 设置，或主界面 settings 图标进入：

```
┌─────────────────────────────────┐
│  设置                          x │
├─────────────────────────────────┤
│                                 │
│  全局快捷键: [Alt+Shift+Q]  [⌨]│
│  [✓] 开机自启动                 │
│  [✓] 粘贴后自动回车             │
│                                 │
│  AI 配置                        │
│  ─────────────────────          │
│  Base URL: [___________________]│
│  Model:    [___________________]│
│  API Key:  [___________________]│
│                                 │
│  [bot 测试连接]                  │
│                                 │
│           [保存]  [取消]         │
└─────────────────────────────────┘
```

通用设置 + AI 配置合并到一个窗口，分割线区分。

---

## 核心流程

### 热键系统

| 热键 | 范围 | 功能 |
|------|------|------|
| `Alt+Shift+Q` | 全局（系统级） | 唤出/隐藏主窗口 |
| `Alt+Q` | 应用内 | 打开 AI 意图填充弹窗 |

统一使用 Q 键家族，降低学习成本。两个热键都在左手区。

热键重复按下（窗口已显示时）：窗口置顶并聚焦搜索栏。Esc 或失焦即隐藏。

### 粘贴流程

```
用户按 Enter（模板无 slot）或完成 slot 编辑后最后 Enter
     ↓
paste_engine:
  1. 用当前插槽值渲染 content（替换所有 {{slotname}}）
  2. 将渲染后文本写入剪贴板
  3. sleep(80ms)
  4. 模拟 Ctrl+V
  5. 如果 [✓] 默认Enter → 模拟 Enter
  6. 更新 use_count
```

### AI 填槽流程（单槽 🤖 按钮）

一次 API 调用批量填充所有已启用的空槽。

```
用户点击插槽旁的 bot 图标
     ↓
ai_filler:
  1. 读取 ai_config
  2. 收集已启用且未填写的槽 → slot_names
  3. 构造 Chat Completion 请求:

     系统提示词:
     "You are a slot-filling assistant. Given a prompt template with slots,
      return values that match the template's context and tone.
      Return ONLY valid JSON, no other text."

     用户消息:
     "Template: {content}
      Slots to fill: [{slot_name}, ...]
      Already filled: {{slot_name: value, ...}}

      Return: {\"slot_name\": \"filled value\", ...}"

  4. POST 到 {base_url}/chat/completions
     - model: 使用配置的 model
     - temperature: 0.3
     - timeout: 30s

  5. 返回处理:
     - 解析 JSON → 提取 slot_name -> value 映射
     - 验证每个 key 是否属于本次填充的槽
     - 匹配成功的填入输入框
     - 匹配失败的值丢弃

  6. 错误处理:
     - JSON 解析失败 → 重试 1 次
     - 重试仍失败 → 提示 "AI 返回格式异常，请手动填写"
     - 网络错误/超时 → 提示 "API 连接失败: {错误信息}"
     - 部分槽解析成功 → 仅填充成功部分，其余留空
```

### 插槽同步

```
保存模板时:
  1. 正则提取 content 中所有 {{slotname}}（去重）
  2. 对比 slots 表中已有记录
  3. 新增的 slotname → INSERT
  4. content 中已不存在的 slotname → 保留不动（不删除），
     用户可手动从 slot_editor 中删除不需要的槽
  5. 已存在的槽 → 保留 default_value 和 ai_enabled 不动
```

### 窗口生命周期

```
开机自启动（可选）
     │
     ▼
┌──────────┐  托盘常驻  ┌──────────────────┐
│ 托盘图标  │──────────▶│ 右键菜单:         │
│ (系统栏)  │           │ • 打开主界面       │
└─────┬────┘           │ • 设置            │
      │                │ • 开机自启 ✓/✗   │
      │ 全局热键唤出    │ • 退出            │
      │ 单击托盘图标     └──────────────────┘
      ▼
┌──────────────┐
│ 主界面显示    │  ← 780×480, 屏幕中上方
└──────┬───────┘
       │
  ┌────┴────┐
  │          │
  ▼          ▼
粘贴完成    Esc / 失焦 /
  │         点击 ✕ / 点击 ─
  ▼          │
┌──────────────┐
│ 窗口隐藏      │  ← 保留已填槽值、搜索词、选中模板
│ 回到托盘      │
└──────────────┘
```

**首次启动：** 创建 quickprompt.db → 注册热键 → 创建托盘 → 气泡通知「QuickPrompt 已就绪，按 Alt+Shift+Q 开始使用」→ 打开主界面。

### "默认Enter" 设置

`[✓] 默认Enter` 是全局设置，存储于 `app_config` 表，跨会话持久化。

---

## 技术决策

- **图标**：使用 Lucide 开源 SVG（MIT License），禁止 emoji
- **剪贴板延迟 80ms**：写入剪贴板后留给系统同步时间
- **热键技术**：使用 `keyboard` 库而非 PySide6 原生快捷键。`keyboard` 通过 Windows 底层键盘 hook 注册系统级全局热键，PySide6 自身只能处理应用内快捷键，不支持跨窗口。备选 `pynput` 和 `pywin32 RegisterHotKey`，但 `keyboard` 的 API 最简洁且冲突检测更友好
- **热键统一 Q 键家族**：`Alt+Shift+Q`（全局唤出）+ `Alt+Q`（AI 填充），降低记忆成本
- **热键冲突处理**：注册失败弹出设置窗口，允许用户更换组合键
- **失去焦点自动隐藏**：主界面失焦后自动隐藏（不是退出）
- **API Key 存本地 SQLite**：不上传，不联网同步
- **不做版本管理**：个人工具无协作需求，`updated_at` + 复制模板覆盖改错场景
- **开机自启动**：通过 Windows 注册表 `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`

## 约束 & 边界条件

- 仅支持 Windows 平台
- AI 填槽是可选功能，未配置 API Key 时 bot 按钮置灰，Alt+Q 不可用
- 热键冲突时提示用户更换组合键
- 模板删除需确认弹窗
- Pin 置顶支持随时开关，状态持久化
- 窗口尺寸/位置关闭时持久化，启动时恢复
