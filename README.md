# Rust 抖音直播通知

每 5 分鐘檢查「大鐵牛」的抖音直播間。只有直播狀態從「未開播」變成「直播中」時，才會在 Badpapa Discord 伺服器的大鐵牛頻道發送 `@everyone` 通知。

## 監測名單

- 大鐵牛：https://live.douyin.com/790473595362

## 獨立架構

這個專案與「陌路逢生」完全分開，使用獨立的 GitHub repository、Cloudflare Worker 排程器和 Discord webhook。

Cloudflare Worker Cron 每 5 分鐘呼叫此 repository 的 `workflow_dispatch` API。GitHub Actions 執行 `monitor.py`，檢查直播狀態並更新 `state.json`。

## 必要 Secrets

- GitHub Repository Secret：`DISCORD_WEBHOOK_URL`
- Cloudflare Worker Secret：`GITHUB_TOKEN`

`GITHUB_TOKEN` 建議使用只限 `jordychen0512-byte/rust-douyin-live-notify` 的 fine-grained personal access token，並給予 Actions `Read and write` 權限。

## 部署排程器

在 `scheduler` 目錄執行：

```sh
npm install
npx wrangler login
npx wrangler secret put GITHUB_TOKEN
npx wrangler deploy
```

Cron 設定在 `scheduler/wrangler.jsonc`，目前為每 5 分鐘執行一次。
