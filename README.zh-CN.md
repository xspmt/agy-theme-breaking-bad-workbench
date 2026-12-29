# Heisenberg Workbench — Antigravity 主题插件

<p align="center">
  <img src="assets/logo.svg" alt="Heisenberg Workbench 图标" width="96" />
</p>

<p align="center">
  <strong>《绝命毒师》动态像素风老白工作台主题插件</strong><br/>
  明暗双模式配色 + 生命周期钩子实时联动 + 嵌入式 99.1% 纯度进度条
</p>

<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong> | <a href="README.zh-TW.md">繁體中文</a>
</p>

---

## 整体效果预览

### 暗色模式 · 地下超级实验室

![暗色模式动态工作台](previews/preview-dark.webp)

### 亮色模式 · 新墨西哥日光实验台

![亮色模式动态工作台](previews/preview-light.webp)

---

## 实时状态联动与 99.1% 纯度进度条

通过 Antigravity 原生插件生命周期钩子（[hooks.json](hooks.json) + [hooks/set_state.py](hooks/set_state.py)），工作台能够实时感知 Agent 当前的执行阶段，让老白、小粉、台面蓝晶的生长量以及嵌入工作台边框里的像素纯度进度条同步变化。

### 1. Thinking — 思考配方中（`20% → 45% → 70% → 90%`）
- **触发钩子**：`PreInvocation`（模型开始思考或规划下一步时触发，随步数逐步推进进度）。
- **画面表现**：老白单手托下巴思考、头顶冒出跳动的 `...` 气泡，小粉挠头紧盯压力表，本生灯保持小火微沸，进度条蓝灯呼吸闪烁。

![思考状态（暗色）](previews/state-think-dark.webp)

<details>
<summary>查看亮色模式预览</summary>

![思考状态（亮色）](previews/state-think-light.webp)

</details>

---

### 2. Working — 疯狂干活制晶中（`30% → 55% → 80% → 95%`）
- **触发钩子**：`PreToolUse`（执行读写文件、终端命令、网页检索等任意工具时触发）。
- **画面表现**：本生灯蓝色火焰飙高，老白向冷凝管与烧瓶倾倒蓝色试剂，小粉狂搅发光酸绿烧瓶、螺旋管脉冲流动、压力表指针抖动；台面蓝晶随执行步数真实越长越多并冒出结晶微粒，进度条亮绿灯流动推进。

![干活状态（暗色）](previews/state-work-dark.webp)

<details>
<summary>查看亮色模式预览</summary>

![干活状态（亮色）](previews/state-work-light.webp)

</details>

---

### 3. Error — 实验翻车冒烟（`ERR!`）
- **触发钩子**：`PostToolUse`（当工具返回 `error` 时触发）或 `Stop`（`terminationReason == "ERROR"`）。
- **画面表现**：左右两只烧瓶同时噗嗤冒出紫灰色卡通黑烟，本生灯熄火，老白头顶弹出红色 `!` 警告气泡，小粉吓得双手抱头；进度条亮红灯并显示 `ERR!`（下一轮工具恢复正常后会自动回到干活状态）。

![报错状态（暗色）](previews/state-error-dark.webp)

<details>
<summary>查看亮色模式预览</summary>

![报错状态（亮色）](previews/state-error-light.webp)

</details>

---

### 4. Standby / Canceled — 开锅待机 / 熄火收摊（`OFF`）
- **触发钩子**：`SessionStart`（新建会话且无其他活跃任务时）或 `Stop`（`terminationReason == "USER_CANCELED"`，用户手动中止时）。
- **画面表现**：本生灯熄灭，老白与小粉停手待机，仪器归于平静；进度条切换灰灯并显示 `OFF`。

![待机或取消状态（暗色）](previews/state-canceled-dark.webp)

<details>
<summary>查看亮色模式预览</summary>

![待机或取消状态（亮色）](previews/state-canceled-light.webp)

</details>

---

### 5. Done — 大丰收欢呼（`99.1%` 经典海森堡纯度）
- **触发钩子**：`Stop`（`terminationReason == "NO_TOOL_CALL"`，且所有活跃会话全部完成时）。
- **画面表现**：工作台纯度进度条直接拉满 **`99.1%`** 并泛起冰蓝与金色波纹；两盘海森堡蓝晶成品堆成山、玻璃结晶罐装满、台面散落闪光晶体；老白叉腰单手高举蓝晶、眼镜闪过白光，小粉高举发光绿烧瓶蹦跳欢呼！

![完成 99.1% 状态（暗色）](previews/state-done-dark.webp)

<details>
<summary>查看亮色模式预览</summary>

![完成 99.1% 状态（亮色）](previews/state-done-light.webp)

</details>

---

### 进度档位与多会话防打架机制

| 本轮累计步数 | `Thinking` 进度 | `Working` 进度 | 托盘蓝晶生长量 |
| :--- | :---: | :---: | :--- |
| 第 `1` 步 | `20%` | `30%` | 少量初始晶种 |
| 第 `2–3` 步 | `45%` | `55%` | 晶体簇初具规模 |
| 第 `4–6` 步 | `70%` | `80%` | 大半托盘铺满蓝晶 |
| 第 `7+` 步 | `90%` | `95%` | 接近满载、持续沸腾 |
| `Stop`（全部完成） | — | **`99.1%`** | 两盘堆满 + 满罐蓝晶 + 欢呼 |

- **多会话协同**：[hooks/set_state.py](hooks/set_state.py) 按 `conversationId` 在系统临时目录中追踪每个活跃会话（自动清理超过 3 分钟的失效记录，不向插件目录写入额外文件）。如果同时开启多个会话，只要还有后台会话在干活，工作台就会保持工作状态；直到所有会话全部完成后，才一起拉满 `99.1%` 欢呼。
- **无 Python 兜底**：主题默认指向内置 48 帧完整剧情循环壁纸（`chat-dark.webp` / `chat-light.webp`）；即便本机未安装 Python，主题与动态像素循环依然可以正常使用。

---

## 核心特性

- **零遮挡阅读区**：老白与小粉缩小并严格收在左右外侧留白区（`5%–19%` 与 `81%–95%`），中间留出超过 **60%** 的纯色无干扰阅读区；工作台蓝晶与纯度进度条刚好贴合在输入框上方。
- **原生像素锐化**：所有壁纸均为 `480×270` 无损动态 WebP，配合 Antigravity 原生 `rendering: "pixelated"` 整数近邻缩放，高分屏下依然粒粒分明，全套 26 个状态文件总计仅约 244 KiB。
- **明暗双模式 & WCAG AA 对比度**：共享预设名 `Heisenberg Workbench`，正文、链接、状态色与代码高亮均通过 WCAG AA 对比度校验。

---

## 安装方法

将本仓库直接克隆到 Antigravity 的全局插件目录中：

### Windows（PowerShell）

```powershell
git clone https://github.com/xspmt/agy-theme-breaking-bad-workbench.git "$env:USERPROFILE\.gemini\config\plugins\heisenberg-workbench"
```

### macOS / Linux

```bash
git clone https://github.com/xspmt/agy-theme-breaking-bad-workbench.git ~/.gemini/config/plugins/heisenberg-workbench
```

### 启用主题

1. 在 Antigravity 中打开 **Plugins / Customizations** 页面（如果刚克隆的插件或 `hooks.json` 尚未被扫描到，重启一次客户端即可）。
2. 点开 **Heisenberg Workbench**，在 **Themes** 区域点击 **Apply**；也可以在 **Settings > Appearance > Preset** 中直接选择 **Heisenberg Workbench**。
3. 确保命令行中可以调用 `python`（Python 3），即可启用 `hooks.json` 实时状态联动。

---

## 配色一览

| 令牌 | 暗色（地下实验室） | 亮色（新墨西哥日光） | 用途 |
| :--- | :--- | :--- | :--- |
| `background` | `#0d181a` | `#f2efe2` | 工作台墙面 / 背景 |
| `foreground` | `#e4f2f5` | `#132126` | 正文文字 |
| `primary` | `#38bdf8` | `#0369a1` | 海森堡冰蓝主色 |
| `codeForeground` | `#a3e635` | `#3f6b06` | 化学酸绿行内代码 |
| `warning` / `keyword` | `#facc15` | `#9a5b04` | 防护服明黄 |

---

## 重新生成或自定义像素动画

需要 Python 3 和 [Pillow](https://python-pillow.org/)：

```bash
pip install pillow
python scripts/render_pixel_lab.py
```

运行后会重新生成 `assets/` 下的全部 `480×270` 无损动态状态壁纸，以及 `previews/` 下的 `960×540` 整体预览与 `960×172` 单状态预览条。

---

## 声明

本项目是受《绝命毒师》启发的非官方、非商业同人界面主题，仓库内所有像素角色与动画均通过 Python 代码原创程序化生成。

## 开源协议

[MIT](LICENSE)
