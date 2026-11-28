# Rust 抖音直播通知

每 5 分鐘檢查「大鐵牛」的抖音直播間。只有直播狀態從「未開播」變成「直播中」時，才會在 Bad PaPa Discord 伺服器的大鐵牛頻道提及「大鐵牛」身分組。

## 監測名單

- 大鐵牛：https://live.douyin.com/790473595362
- SUSU 舒克：https://live.douyin.com/205453876980

## 運作方式

這個專案與「陌路逢生」完全分開，使用獨立的 GitHub repository、GitHub Actions 排程和 Discord webhook。

GitHub Actions 每 5 分鐘執行 `monitor.py`，檢查直播狀態並更新 `state.json`。也可以在 Actions 頁面手動執行。

## 必要設定

- GitHub Repository Secret：`DISCORD_WEBHOOK_URL`
- GitHub Repository Variable：`DISCORD_ROLE_ID`

不需要 Cloudflare、額外伺服器或 personal access token。
