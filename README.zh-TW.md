# Heisenberg Workbench — Antigravity 主題外掛

<p align="center">
  <img src="assets/logo.svg" alt="Heisenberg Workbench 圖示" width="96" />
</p>

<p align="center">
  <strong>《絕命毒師》動態像素風老白工作台主題外掛</strong><br/>
  深淺雙模式配色 + 生命週期鉤子即時聯動 + 內嵌式 99.1% 純度進度條
</p>

<p align="center">
  <a href="README.md">English</a> | <a href="README.zh-CN.md">简体中文</a> | <strong>繁體中文</strong>
</p>

---

## 整體效果預覽

### 深色模式 · 地下超級實驗室

![深色模式動態工作台](previews/preview-dark.webp)

### 淺色模式 · 新墨西哥日光實驗台

![淺色模式動態工作台](previews/preview-light.webp)

---

## 即時狀態聯動與 99.1% 純度進度條

透過 Antigravity 原生外掛生命週期鉤子（[hooks.json](hooks.json) + [hooks/set_state.py](hooks/set_state.py)），工作台會即時感知 Agent 目前的執行階段，讓老白、小粉、檯面藍晶的生長量，以及嵌入工作台邊框內的像素純度進度條同步變化。

### 1. Thinking — 思考配方中（`20% → 45% → 70% → 90%`）
- **觸發鉤子**：`PreInvocation`（模型開始思考或規劃下一步時觸發，並隨步數逐步推進進度）。
- **畫面表現**：老白單手托下巴思考、頭頂冒出跳動的 `...` 氣泡，小粉撓頭緊盯壓力錶，本生燈保持小火微沸，進度條藍燈呼吸閃爍。

![思考狀態（深色）](previews/state-think-dark.webp)

<details>
<summary>檢視淺色模式預覽</summary>

![思考狀態（淺色）](previews/state-think-light.webp)

</details>

---

### 2. Working — 火力全開製晶中（`30% → 55% → 80% → 95%`）
- **觸發鉤子**：`PreToolUse`（執行讀寫檔案、終端機指令、網頁檢索等任意工具時觸發）。
- **畫面表現**：本生燈藍色火焰飆高，老白向冷凝管與燒瓶傾倒藍色試劑，小粉猛力攪拌發光酸綠燒瓶、螺旋管脈衝流動、壓力錶指針抖動；檯面藍晶隨執行步數真實越長越多並冒出結晶微粒，進度條亮綠燈流動推進。

![工作狀態（深色）](previews/state-work-dark.webp)

<details>
<summary>檢視淺色模式預覽</summary>

![工作狀態（淺色）](previews/state-work-light.webp)

</details>

---

### 3. Error — 實驗翻車冒煙（`ERR!`）
- **觸發鉤子**：`PostToolUse`（當工具回傳 `error` 時觸發）或 `Stop`（`terminationReason == "ERROR"`）。
- **畫面表現**：左右兩只燒瓶同時噗嗤冒出紫灰色卡通黑煙，本生燈熄火，老白頭頂彈出紅色 `!` 警告氣泡，小粉嚇得雙手抱頭；進度條亮紅燈並顯示 `ERR!`（下一輪工具恢復正常後會自動回到工作狀態）。

![錯誤狀態（深色）](previews/state-error-dark.webp)

<details>
<summary>檢視淺色模式預覽</summary>

![錯誤狀態（淺色）](previews/state-error-light.webp)

</details>

---

### 4. Standby / Canceled — 開鍋待機 / 熄火收攤（`OFF`）
- **觸發鉤子**：`SessionStart`（開啟新對話且無其他活躍任務時）或 `Stop`（`terminationReason == "USER_CANCELED"`，使用者手動中止時）。
- **畫面表現**：本生燈熄滅，老白與小粉停手待機，儀器歸於平靜；進度條切換灰燈並顯示 `OFF`。

![待機或取消狀態（深色）](previews/state-canceled-dark.webp)

<details>
<summary>檢視淺色模式預覽</summary>

![待機或取消狀態（淺色）](previews/state-canceled-light.webp)

</details>

---

### 5. Done — 大豐收歡呼（`99.1%` 經典海森堡純度）
- **觸發鉤子**：`Stop`（`terminationReason == "NO_TOOL_CALL"`，且所有活躍對話全部完成時）。
- **畫面表現**：工作台純度進度條直接拉滿 **`99.1%`** 並泛起冰藍與金色波紋；兩盤海森堡藍晶成品堆成山、玻璃結晶罐裝滿、檯面散落閃光晶體；老白叉腰單手高舉藍晶、眼鏡閃過白光，小粉高舉發光綠燒瓶蹦跳歡呼！

![完成 99.1% 狀態（深色）](previews/state-done-dark.webp)

<details>
<summary>檢視淺色模式預覽</summary>

![完成 99.1% 狀態（淺色）](previews/state-done-light.webp)

</details>

---

### 進度檔位與多對話防衝突機制

| 本輪累計步數 | `Thinking` 進度 | `Working` 進度 | 托盤藍晶生長量 |
| :--- | :---: | :---: | :--- |
| 第 `1` 步 | `20%` | `30%` | 少量初始晶種 |
| 第 `2–3` 步 | `45%` | `55%` | 晶體簇初具規模 |
| 第 `4–6` 步 | `70%` | `80%` | 大半托盤鋪滿藍晶 |
| 第 `7+` 步 | `90%` | `95%` | 接近滿載、持續沸騰 |
| `Stop`（全部完成） | — | **`99.1%`** | 兩盤堆滿 + 滿罐藍晶 + 歡呼 |

- **多對話協同**：[hooks/set_state.py](hooks/set_state.py) 依 `conversationId` 在系統暫存目錄中追蹤每個活躍對話（自動清理超過 3 分鐘的失效紀錄，不向外掛目錄寫入多餘檔案）。若同時開啟多個對話，只要仍有背景對話在運作，工作台就會維持工作狀態；直到所有對話皆完成後，才一同拉滿 `99.1%` 歡呼。
- **無 Python 備援**：主題預設指向內建 48 幀完整劇情循環桌布（`chat-dark.webp` / `chat-light.webp`）；即使本機未安裝 Python，主題與動態像素循環依然可正常運作。

---

## 核心特色

- **零遮擋閱讀區**：老白與小粉縮小並嚴格收在左右外側留白區（`5%–19%` 與 `81%–95%`），中央保留超過 **60%** 的純色無干擾閱讀區；工作台藍晶與純度進度條恰好貼合於輸入框上方。
- **原生像素銳化**：所有桌布皆為 `480×270` 無損動態 WebP，搭配 Antigravity 原生 `rendering: "pixelated"` 整數最近鄰縮放，在高解析度螢幕下依然粒粒分明，全套 26 個狀態素材總計僅約 244 KiB。
- **深淺雙模式 & WCAG AA 對比度**：共用預設名稱 `Heisenberg Workbench`，正文、連結、狀態色與程式碼語法高亮皆通過 WCAG AA 對比度檢驗。

---

## 安裝方式

將本儲存庫直接複製（clone）至 Antigravity 的全域外掛目錄中：

### Windows（PowerShell）

```powershell
git clone https://github.com/xspmt/agy-theme-breaking-bad-workbench.git "$env:USERPROFILE\.gemini\config\plugins\heisenberg-workbench"
```

### macOS / Linux

```bash
git clone https://github.com/xspmt/agy-theme-breaking-bad-workbench.git ~/.gemini/config/plugins/heisenberg-workbench
```

### 套用主題

1. 在 Antigravity 中開啟 **Plugins / Customizations** 頁面（若剛下載的外掛目錄或 `hooks.json` 尚未被偵測到，重新啟動一次桌面端即可）。
2. 點開 **Heisenberg Workbench**，在 **Themes** 區塊點擊 **Apply**；或於 **Settings > Appearance > Preset** 中直接選擇 **Heisenberg Workbench**。
3. 確認終端機環境可呼叫 `python`（Python 3），即可啟用 `hooks.json` 即時狀態聯動。

---

## 配色一覽

| 色彩變數 | 深色（地下實驗室） | 淺色（新墨西哥日光） | 用途 |
| :--- | :--- | :--- | :--- |
| `background` | `#0d181a` | `#f2efe2` | 工作台牆面 / 背景 |
| `foreground` | `#e4f2f5` | `#132126` | 正文文字 |
| `primary` | `#38bdf8` | `#0369a1` | 海森堡冰藍主色 |
| `codeForeground` | `#a3e635` | `#3f6b06` | 化學酸綠行內程式碼 |
| `warning` / `keyword` | `#facc15` | `#9a5b04` | 防護服明黃 |

---

## 重新產生或自訂像素動畫

需要 Python 3 與 [Pillow](https://python-pillow.org/)：

```bash
pip install pillow
python scripts/render_pixel_lab.py
```

執行後將重新產生 `assets/` 底下的全部 `480×270` 無損動態狀態桌布，以及 `previews/` 底下的 `960×540` 整體預覽與 `960×172` 單狀態預覽條。

---

## 免責聲明

本專案為受《絕命毒師》啟發之非官方、非商業同人介面主題，儲存庫內所有像素角色與動畫均透過 Python 程式碼原創程式化產生。

## 授權條款

[MIT](LICENSE)
