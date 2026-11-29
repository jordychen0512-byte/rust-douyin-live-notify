# Rust 抖音直播通知

每 10 分鐘檢查指定的抖音直播間。只有直播狀態從「未開播」變成「直播中」時，才會在 Bad PaPa Discord 伺服器的「rust直播通知」頻道提及「RUST」身分組。

## 監測名單

- 大鐵牛：https://live.douyin.com/790473595362
- SUSU 舒克：https://live.douyin.com/205453876980

## 運作方式

這個專案與「陌路逢生」完全分開，使用獨立的 GitHub repository、Cloudflare Worker、GitHub Actions 排程和 Discord webhook。

Cloudflare Worker 每 10 分鐘主動觸發 GitHub Actions。GitHub Actions 也保留每 10 分鐘的原生排程作備援，並可在 Actions 頁面手動執行。GitHub 原生排程可能延遲或略過，因此 Cloudflare 是主要觸發來源。

## 必要設定

- GitHub Repository Secret：`DISCORD_WEBHOOK_URL`
- GitHub Repository Variable：`DISCORD_ROLE_ID`
- Cloudflare Worker Secret：`GITHUB_TOKEN`

`GITHUB_TOKEN` 使用只授權 `jordychen0512-byte/rust-douyin-live-notify` 的 fine-grained personal access token，Repository permissions 僅需 Actions **Read and write**。

## 部署 Cloudflare 排程器

在 `scheduler/` 目錄執行：

```sh
npx wrangler login
npx wrangler secret put GITHUB_TOKEN
npx wrangler deploy
```

Worker 名稱為 `rust-douyin-live-notify-scheduler`，Cron 為每 10 分鐘一次。
