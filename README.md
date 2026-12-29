# Heisenberg Workbench — Antigravity UI Theme Plugin

<p align="center">
  <img src="assets/logo.svg" alt="Heisenberg Workbench Logo" width="96" />
</p>

<p align="center">
  <strong>Animated Pixel-Art Breaking Bad Workbench Theme for Google Antigravity</strong><br/>
  Paired Dark &amp; Light modes with real-time lifecycle hook sync and an embedded 99.1% purity progress bar.
</p>

<p align="center">
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a>
</p>

---

## Full Workbench Preview

### Dark Mode · Underground Superlab

![Dark Mode Animated Workbench](previews/preview-dark.webp)

### Light Mode · New Mexico Sunlit Lab

![Light Mode Animated Workbench](previews/preview-light.webp)

---

## Real-Time Agent State Sync & 99.1% Purity Bar

Using Antigravity's built-in plugin lifecycle hooks ([hooks.json](hooks.json) + [hooks/set_state.py](hooks/set_state.py)), the workbench reacts live to your agent's execution state, updating Walter White, Jesse Pinkman, the growing blue crystal trays, and the embedded pixel-art purity gauge in real time.

### 1. Thinking (`20% → 45% → 70% → 90%`)
- **Hook Trigger**: `PreInvocation` (fires when the model begins reasoning or planning the next step, advancing progress as steps accumulate).
- **Visuals**: Walter rests a hand on his chin with an animated `...` thought bubble, Jesse checks the pressure gauge, the Bunsen burner simmers softly, and the status LED pulses blue.

![Thinking State (Dark)](previews/state-think-dark.webp)

<details>
<summary>Light Mode Preview</summary>

![Thinking State (Light)](previews/state-think-light.webp)

</details>

---

### 2. Working (`30% → 55% → 80% → 95%`)
- **Hook Trigger**: `PreToolUse` (fires whenever a tool runs — reading/editing files, shell commands, web searches, etc.).
- **Visuals**: The Bunsen burner flame roars higher, Walter pours glowing blue reagent into the coiled condenser, Jesse vigorously stirs the bubbling acid-green Erlenmeyer flask while the pressure needle jitters, and blue crystals visibly grow across the trays with rising synthesis sparkles as the green-lit progress bar flows forward.

![Working State (Dark)](previews/state-work-dark.webp)

<details>
<summary>Light Mode Preview</summary>

![Working State (Light)](previews/state-work-light.webp)

</details>

---

### 3. Error (`ERR!`)
- **Hook Trigger**: `PostToolUse` (when a tool returns an `error`) or `Stop` (`terminationReason == "ERROR"`).
- **Visuals**: Both flasks puff dark cartoon smoke clouds, the burner cuts out, Walter gets a red `!` alert bubble, Jesse grabs his beanie in shock, and the gauge flashes red with `ERR!`. It automatically resumes cooking on the next successful tool call.

![Error State (Dark)](previews/state-error-dark.webp)

<details>
<summary>Light Mode Preview</summary>

![Error State (Light)](previews/state-error-light.webp)

</details>

---

### 4. Standby / Canceled (`OFF`)
- **Hook Trigger**: `SessionStart` (when opening a fresh chat with no other active runs) or `Stop` (`terminationReason == "USER_CANCELED"`).
- **Visuals**: The Bunsen burner is turned off, both characters stand calmly at the bench, and the gauge switches to a neutral gray LED reading `OFF`.

![Standby / Canceled State (Dark)](previews/state-canceled-dark.webp)

<details>
<summary>Light Mode Preview</summary>

![Standby / Canceled State (Light)](previews/state-canceled-light.webp)

</details>

---

### 5. Done (`99.1%` Pure Harvest)
- **Hook Trigger**: `Stop` (`terminationReason == "NO_TOOL_CALL"` once all active conversations finish).
- **Visuals**: The purity bar fills to **`99.1%`** with a shimmering cyan-and-gold wave, both stainless-steel trays overflow with sparkling blue crystal mountains, the specimen jar fills to the brim, Walter smugly holds up a crystal with glinting glasses, and Jesse leaps in triumph!

![Done 99.1% State (Dark)](previews/state-done-dark.webp)

<details>
<summary>Light Mode Preview</summary>

![Done 99.1% State (Light)](previews/state-done-light.webp)

</details>

---

### Progress Tiers & Multi-Session Sync

| Cumulative Turn Steps | `Thinking` Bar | `Working` Bar | Blue Crystal Yield |
| :--- | :---: | :---: | :--- |
| Step `1` | `20%` | `30%` | Early seed crystals |
| Steps `2–3` | `45%` | `55%` | Growing crystal clusters |
| Steps `4–6` | `70%` | `80%` | Trays mostly filled |
| Steps `7+` | `90%` | `95%` | Near full capacity, boiling fast |
| `Stop` (all done) | — | **`99.1%`** | Overflowing trays + full jar + celebration |

- **Multi-Session Awareness**: [hooks/set_state.py](hooks/set_state.py) tracks active sessions by `conversationId` inside the OS temp directory (automatically expiring stale entries after 3 minutes without writing extra files to the plugin folder). If another conversation is still running in the background, the lab keeps working until every active session finishes.
- **Zero-Dependency Fallback**: The themes default to the built-in 48-frame story loop (`chat-dark.webp` / `chat-light.webp`), so the animated pixel workbench still works even if Python isn't installed.

---

## Highlights

- **Reading-First Layout**: Characters and lab rigs are tucked cleanly into the outer margins (`5%–19%` left, `81%–95%` right), leaving **60%+ unobstructed center canvas** for chat prose and code. The crystal trays and purity gauge sit right above the composer bar.
- **Razor-Sharp Pixel Art**: Every wallpaper is a `480×270` lossless animated WebP rendered with Antigravity's native `rendering: "pixelated"` nearest-neighbor scaling. All 26 state assets combined total only ~244 KiB.
- **Paired Dark & Light Modes**: Registered under the shared preset label `Heisenberg Workbench` with WCAG AA verified contrast ratios across UI controls and syntax highlighting.

---

## Installation

Clone this repository directly into your Antigravity global plugins directory:

### Windows (PowerShell)

```powershell
git clone https://github.com/xspmt/agy-theme-breaking-bad-workbench.git "$env:USERPROFILE\.gemini\config\plugins\heisenberg-workbench"
```

### macOS / Linux

```bash
git clone https://github.com/xspmt/agy-theme-breaking-bad-workbench.git ~/.gemini/config/plugins/heisenberg-workbench
```

### Apply the Theme

1. Open **Plugins / Customizations** in Antigravity (restart the desktop app once if the newly cloned folder or `hooks.json` hasn't been picked up yet).
2. Open **Heisenberg Workbench** and click **Apply** under **Themes** — or go to **Settings > Appearance > Preset** and select **Heisenberg Workbench**.
3. Ensure `python` (Python 3) is available in your `PATH` to enable real-time `hooks.json` state syncing.

---

## Color Palette

| Token | Dark (`Superlab`) | Light (`New Mexico Lab`) | Role |
| :--- | :--- | :--- | :--- |
| `background` | `#0d181a` | `#f2efe2` | Workbench wall / canvas |
| `foreground` | `#e4f2f5` | `#132126` | Body text |
| `primary` | `#38bdf8` | `#0369a1` | Heisenberg Ice Blue |
| `codeForeground` | `#a3e635` | `#3f6b06` | Chemical Acid Green |
| `warning` / `keyword` | `#facc15` | `#9a5b04` | Hazmat Yellow |

---

## Customizing & Regenerating Assets

Requires Python 3 and [Pillow](https://python-pillow.org/):

```bash
pip install pillow
python scripts/render_pixel_lab.py
```

This rebuilds all `480×270` lossless animated state WebPs under `assets/`, along with the `960×540` full previews and `960×172` per-state preview strips under `previews/`.

---

## Disclaimer

This is an unofficial, non-commercial fan-made UI theme inspired by *Breaking Bad*. All pixel-art sprites and animations in this repository are original procedural artwork created with Python.

## License

[MIT](LICENSE)
