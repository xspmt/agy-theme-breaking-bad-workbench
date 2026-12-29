# Heisenberg Workbench — Antigravity UI Theme Plugin

<p align="center">
  <img src="assets/logo.svg" alt="Heisenberg Workbench Logo" width="96" />
</p>

<p align="center">
  <strong>Animated Pixel-Art Breaking Bad Workbench Theme for Google Antigravity</strong><br/>
  《绝命毒师》动态像素风老白工作台主题插件（明暗双模式 + 实时状态钩子联动 + 99.1% 纯度进度条）
</p>

---

## Full Workbench Preview / 整体效果预览

### Dark Mode · Underground Superlab（暗色模式 · 地下超级实验室）

![Dark Mode Animated Workbench](previews/preview-dark.webp)

### Light Mode · New Mexico Sunlit Lab（亮色模式 · 新墨西哥日光实验台）

![Light Mode Animated Workbench](previews/preview-light.webp)

---

## Real-Time Agent State Sync & 99.1% Purity Bar / 实时状态联动与纯度进度条

Through Antigravity's built-in plugin lifecycle hooks ([hooks.json](hooks.json) + [hooks/set_state.py](hooks/set_state.py)), the workbench reacts live to what your agent is actually doing, advancing the embedded pixel-art purity gauge and growing the blue crystal batch step by step:

通过 Antigravity 原生插件生命周期钩子（[hooks.json](hooks.json) + [hooks/set_state.py](hooks/set_state.py)），工作台会实时感知 Agent 当前所处的执行阶段，让老白、小粉、蓝晶生长量以及工作台边框里的像素纯度进度条同步变化：

### 1. Thinking — 思考配方中（`20% → 45% → 70% → 90%`）
- **Trigger / 触发钩子**：`PreInvocation`（模型开始思考 / 规划下一步时触发，随步数逐步推进进度）
- **Visual / 画面表现**：老白单手托下巴思考、头顶冒出跳动的 `...` 气泡，小粉挠头盯着压力表，本生灯保持小火微沸；进度条蓝灯呼吸闪烁。

![Thinking State (Dark)](previews/state-think-dark.webp)

<details>
<summary>Light Mode Preview / 亮色模式预览</summary>

![Thinking State (Light)](previews/state-think-light.webp)

</details>

---

### 2. Working — 疯狂干活制晶中（`30% → 55% → 80% → 95%`）
- **Trigger / 触发钩子**：`PreToolUse`（执行读写文件、终端命令、网页检索等任意工具时触发）
- **Visual / 画面表现**：本生灯蓝色火焰飙高、老白向冷凝管与烧瓶倾倒蓝色试剂，小粉狂搅发光酸绿烧瓶、螺旋管脉冲流动、压力表指针抖动；台面蓝晶随执行步数真实越长越多并冒出结晶微粒，进度条亮绿灯流动推进。

![Working State (Dark)](previews/state-work-dark.webp)

<details>
<summary>Light Mode Preview / 亮色模式预览</summary>

![Working State (Light)](previews/state-work-light.webp)

</details>

---

### 3. Error — 实验翻车冒烟（`ERR!`）
- **Trigger / 触发钩子**：`PostToolUse`（当工具返回 `error` 时触发）或 `Stop`（`terminationReason == "ERROR"`）
- **Visual / 画面表现**：左右两只烧瓶同时噗嗤冒出紫灰色卡通黑烟，本生灯熄火，老白头顶弹出红色 `!` 警告气泡，小粉吓得双手抱头；进度条亮红灯并显示 `ERR!`（下一轮工具恢复正常后会自动回到干活状态）。

![Error State (Dark)](previews/state-error-dark.webp)

<details>
<summary>Light Mode Preview / 亮色模式预览</summary>

![Error State (Light)](previews/state-error-light.webp)

</details>

---

### 4. Standby / Canceled — 开锅待机 / 熄火收摊（`OFF`）
- **Trigger / 触发钩子**：`SessionStart`（新建会话且无其他活跃任务时）或 `Stop`（`terminationReason == "USER_CANCELED"`，用户手动中止时）
- **Visual / 画面表现**：本生灯熄灭，老白与小粉停手待机，仪器归于平静；进度条切换灰灯并显示 `OFF`。

![Standby / Canceled State (Dark)](previews/state-canceled-dark.webp)

<details>
<summary>Light Mode Preview / 亮色模式预览</summary>

![Standby / Canceled State (Light)](previews/state-canceled-light.webp)

</details>

---

### 5. Done — 大丰收欢呼（`99.1%` 经典海森堡纯度！）
- **Trigger / 触发钩子**：`Stop`（`terminationReason == "NO_TOOL_CALL"`，且所有活跃会话全部完成时）
- **Visual / 画面表现**：工作台纯度进度条直接拉满 **`99.1%`** 并泛起冰蓝与金色波纹！两盘海森堡蓝晶成品堆成山、玻璃结晶罐装满、台面散落闪光晶体；老白叉腰单手高举蓝晶、眼镜闪过白光，小粉高举发光绿烧瓶蹦跳欢呼！

![Done 99.1% State (Dark)](previews/state-done-dark.webp)

<details>
<summary>Light Mode Preview / 亮色模式预览</summary>

![Done 99.1% State (Light)](previews/state-done-light.webp)

</details>

---

### How Progress Tiers & Multi-Session Sync Work / 进度档位与多会话防打架机制

| Step Count（本轮累计步数） | `Thinking` 进度 | `Working` 进度 | 托盘蓝晶生长量 |
| :--- | :---: | :---: | :--- |
| Step `1` | `20%` | `30%` | 少量初始晶种 |
| Steps `2–3` | `45%` | `55%` | 晶体簇初具规模 |
| Steps `4–6` | `70%` | `80%` | 大半托盘铺满蓝晶 |
| Steps `7+` | `90%` | `95%` | 接近满载、持续沸腾 |
| `Stop`（全部完成） | — | **`99.1%`** | 两盘堆满 + 满罐蓝晶 + 欢呼 |

- **Multi-Session Awareness / 多会话协同**：[hooks/set_state.py](hooks/set_state.py) 按 `conversationId` 在系统临时目录中追踪每个活跃会话（自动清理超过 3 分钟的僵尸记录，且不向插件目录写入多余文件）。如果同时开着多个会话，只要还有后台会话在干活，工作台就会保持工作状态；直到所有会话全部完成，才会一起拉满 `99.1%` 欢呼。
- **Graceful Fallback / 无 Python 兜底**：主题默认指向内置 48 帧完整剧情循环壁纸（`chat-dark.webp` / `chat-light.webp`）；即使环境未安装 Python，主题与像素循环动画也能正常使用。

---

## Key Highlights / 核心特性

- **Reading-First Layout / 零遮挡阅读区**：老白与小粉缩小并严格收在左右外侧留白区（`5%–19%` 与 `81%–95%`），中间留出超过 **60%** 的纯色无干扰阅读区；工作台蓝晶与纯度进度条刚好贴合在输入框上方。
- **Crisp Pixel Art / 原生像素锐化**：所有壁纸均为 `480×270` 无损动态 WebP，配合 Antigravity `rendering: "pixelated"` 整数近邻缩放，高分屏下依然粒粒分明、全套 26 个状态文件总计仅 ~244 KiB。
- **Paired Dark & Light Modes / 明暗双模式 & WCAG AA 对比度**：共享预设名 `Heisenberg Workbench`，全套前景、链接、状态色与语法高亮均通过 WCAG AA 对比度校验。

---

## Installation / 安装方法

Clone this repository directly into your Antigravity global plugins directory:

### Windows (PowerShell)

```powershell
git clone https://github.com/xspmt/agy-theme-breaking-bad-workbench.git "$env:USERPROFILE\.gemini\config\plugins\heisenberg-workbench"
```

### macOS / Linux

```bash
git clone https://github.com/xspmt/agy-theme-breaking-bad-workbench.git ~/.gemini/config/plugins/heisenberg-workbench
```

### Apply the Theme / 启用主题

1. Open **Plugins / Customizations** in Antigravity (restart the desktop app once if the newly cloned directory or `hooks.json` hasn't been picked up yet).
2. Open **Heisenberg Workbench** and click **Apply** under **Themes** — or go to **Settings > Appearance > Preset** and select **Heisenberg Workbench**.
3. Make sure `python` (Python 3) is available in your `PATH` to enable real-time `hooks.json` state switching.

---

## Color Palette / 配色一览

| Token | Dark (`Superlab`) | Light (`New Mexico Lab`) | Role |
| :--- | :--- | :--- | :--- |
| `background` | `#0d181a` | `#f2efe2` | Workbench wall / canvas |
| `foreground` | `#e4f2f5` | `#132126` | Body text |
| `primary` | `#38bdf8` | `#0369a1` | Heisenberg Ice Blue |
| `codeForeground` | `#a3e635` | `#3f6b06` | Chemical Acid Green |
| `warning` / `keyword` | `#facc15` | `#9a5b04` | Hazmat Yellow |

---

## Regenerating or Customizing the Pixel Art / 重新生成或魔改像素动画

Requires Python 3 and [Pillow](https://python-pillow.org/):

```bash
pip install pillow
python scripts/render_pixel_lab.py
```

This rebuilds all `480×270` lossless animated state WebPs under `assets/` as well as the `960×540` full previews and `960×172` per-state preview strips under `previews/`.

---

## Disclaimer / 声明

This is an unofficial, non-commercial fan-made UI theme inspired by *Breaking Bad*. All pixel-art sprites and animations in this repository are original procedural artwork created with Python.

## License

[MIT](LICENSE)
