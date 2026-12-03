import asyncio
import json
import os
from pathlib import Path

import requests
from streamget import DouyinLiveStream


STREAMERS = {
    "da_tie_niu": {
        "name": "大鐵牛",
        "url": "https://live.douyin.com/790473595362",
    },
    "susu_shuke": {
        "name": "SUSU 舒克",
        "url": "https://live.douyin.com/205453876980",
    },
}

STATE_FILE = Path("state.json")
WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")
DISCORD_ROLE_ID = os.environ.get("DISCORD_ROLE_ID")


def load_state():
    """讀取上次直播狀態；新加入的直播主預設為未開播。"""
    if STATE_FILE.exists():
        try:
            state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            return {
                streamer_id: bool(state.get(streamer_id, False))
                for streamer_id in STREAMERS
            }
        except (OSError, json.JSONDecodeError):
            pass

    return {streamer_id: False for streamer_id in STREAMERS}


def save_state(state):
    """儲存狀態，避免同一場直播重複通知。"""
    STATE_FILE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


DOUYIN_ATTEMPTS = 3
DOUYIN_TIMEOUT_SECONDS = 10
MAX_CONCURRENT_CHECKS = 3


async def check_stream(streamer):
    for attempt in range(1, DOUYIN_ATTEMPTS + 1):
        try:
            live = DouyinLiveStream()
            data = await asyncio.wait_for(
                live.fetch_web_stream_data(streamer["url"]),
                timeout=DOUYIN_TIMEOUT_SECONDS,
            )
            if not isinstance(data, dict):
                raise ValueError("抖音未回傳有效資料")
            flag, status = data.get("is_live"), data.get("status")
            status_known = type(status) is int and status in (2, 4)
            if type(flag) is bool:
                if status_known and flag != (status == 2):
                    raise ValueError("抖音回傳互相矛盾的直播狀態")
                is_live = flag
            elif status_known:
                is_live = status == 2
            else:
                raise ValueError("抖音未回傳可辨識的直播狀態")
            return {
                "is_live": is_live,
                "title": data.get("title") or "抖音直播",
            }
        except Exception as error:
            if attempt == DOUYIN_ATTEMPTS:
                raise
            print(f"{streamer['name']} 查詢暫時失敗（{attempt}/{DOUYIN_ATTEMPTS}）：{type(error).__name__}，稍後重試")
            await asyncio.sleep(attempt)


async def collect_stream_results():
    # 只並行查詢；通知與狀態寫入仍依原本名單次序處理。
    limit = asyncio.Semaphore(MAX_CONCURRENT_CHECKS)

    async def check_one(streamer):
        async with limit:
            return await check_stream(streamer)

    return await asyncio.gather(
        *(check_one(streamer) for streamer in STREAMERS.values()),
        return_exceptions=True,
    )


def send_discord_notification(streamer, info):
    if not WEBHOOK_URL:
        print("未設定 DISCORD_WEBHOOK_URL")
        return False

    if not DISCORD_ROLE_ID:
        print("未設定 DISCORD_ROLE_ID")
        return False

    payload = {
        "content": f"<@&{DISCORD_ROLE_ID}>\n\n🔴 **{streamer['name']} 開播了！**",
        "embeds": [
            {
                "title": info["title"],
                "url": streamer["url"],
                "description": "點擊標題前往抖音直播間。",
                "color": 15158332,
                "footer": {"text": "Rust 抖音直播通知"},
            }
        ],
        "allowed_mentions": {"parse": [], "roles": [DISCORD_ROLE_ID]},
    }

    try:
        response = requests.post(WEBHOOK_URL, json=payload, timeout=15)
        response.raise_for_status()
        print(f"已通知 Discord：{streamer['name']}")
        return True
    except requests.RequestException as error:
        print(f"Discord 通知失敗：{error}")
        return False


async def main():
    state = load_state()

    results = await collect_stream_results()
    for (streamer_id, streamer), info in zip(STREAMERS.items(), results):
        previous_live = state.get(streamer_id, False)

        if isinstance(info, asyncio.CancelledError):
            raise info
        if isinstance(info, Exception):
            print(f"::warning::{streamer['name']} 檢查失敗，保留上次狀態：{type(info).__name__}")
            continue

        current_live = info["is_live"]
        print(f"{streamer['name']}：{'直播中' if current_live else '未開播'}")

        if current_live and not previous_live:
            if send_discord_notification(streamer, info):
                state[streamer_id] = True
        elif not current_live and previous_live:
            state[streamer_id] = False

    save_state(state)


if __name__ == "__main__":
    asyncio.run(main())
