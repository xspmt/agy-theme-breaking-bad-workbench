# Heisenberg Workbench — Antigravity UI Theme Plugin

<p align="center">
  <img src="assets/logo.svg" alt="Heisenberg Workbench Logo" width="96" />
</p>

<p align="center">
  <strong>Animated Pixel-Art Breaking Bad × Rick &amp; Morty Workbench Theme for Google Antigravity</strong><br/>
  《绝命毒师 × 瑞克和莫蒂》动态像素风老白工作台主题插件（明暗双模式）
</p>

---

## Preview / 效果预览

### Dark Mode · Underground Superlab（暗色模式 · 地下超级实验室）

![Dark Mode Animated Workbench](previews/preview-dark.webp)

### Light Mode · New Mexico Sunlit Lab（亮色模式 · 新墨西哥日光实验台）

![Light Mode Animated Workbench](previews/preview-light.webp)

---

## Features / 特性

- **Animated Pixel-Art Storytelling (48-frame lossless WebP, `rendering: "pixelated"`)**:
  - **Cooking Phase (8s)**: Walter White (left) pours glowing blue reagent into a coiled glass condenser over a flickering Bunsen burner, while Jesse Pinkman (right) stirs a bubbling neon portal-green Erlenmeyer flask with a ticking pressure gauge. In the center, blue crystals progressively grow across two stainless-steel trays and fill up the specimen jar.
  - **Harvest Celebration (3.5s)**: Both trays overflow with sparkling blue crystal mountains; Walt strikes a smug pose with a glinting-glasses crystal showcase, and Jesse throws both arms up in victory!
- **Reading-First Layout / 零遮挡阅读区**:
  - Both characters and lab rigs sit strictly in the outer left (`5%–19%`) and right (`81%–95%`) margins, leaving **60%+ unobstructed center canvas** for chat prose and code.
  - Dedicated `home` and `chat` animations positioned to match Antigravity's Home vertical fade mask and Chat composer bar.
- **Paired Dark & Light Modes / 明暗双模式 & WCAG AA 对比度**:
  - Shared preset name `Heisenberg Workbench` across Dark and Light modes.
  - Custom syntax highlighting inspired by Heisenberg Ice Blue (`#38bdf8`), Rick's Portal Acid Green (`#a3e635`), and Hazmat Yellow (`#facc15`), all verified against WCAG AA contrast ratios.
- **100% Procedural & Hackable / 纯代码生成、可自由定制**:
  - All animated pixel-art WebPs are generated cleanly from [scripts/render_pixel_lab.py](scripts/render_pixel_lab.py) using Pillow.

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

1. Open **Plugins / Customizations** in Antigravity (restart the desktop app once if the newly cloned directory hasn't appeared yet).
2. Open **Heisenberg Workbench** and click **Apply** under **Themes** — or go to **Settings > Appearance > Preset** and select **Heisenberg Workbench**.
3. Open **New chat** or any conversation to see Walter and Jesse cooking on your workbench!

---

## Color Palette / 配色一览

| Token | Dark (`Superlab`) | Light (`New Mexico Lab`) | Role |
| :--- | :--- | :--- | :--- |
| `background` | `#0d181a` | `#f2efe2` | Workbench wall / canvas |
| `foreground` | `#e4f2f5` | `#132126` | Body text |
| `primary` | `#38bdf8` | `#0369a1` | Heisenberg Ice Blue |
| `codeForeground` | `#a3e635` | `#3f6b06` | Rick Portal Acid Green |
| `warning` / `keyword` | `#facc15` | `#9a5b04` | Hazmat Yellow |

---

## Regenerating or Customizing the Pixel Art / 重新生成或魔改像素动画

Requires Python 3 and [Pillow](https://python-pillow.org/):

```bash
pip install pillow
python scripts/render_pixel_lab.py
```

This rebuilds all four `480×270` lossless animated wallpapers under `assets/` and the `960×540` crisp README previews under `previews/`.

---

## Disclaimer / 声明

This is an unofficial, non-commercial fan-made UI theme inspired by *Breaking Bad* and *Rick and Morty*. All pixel-art sprites and animations in this repository are original procedural artwork created with Python.

## License

[MIT](LICENSE)
