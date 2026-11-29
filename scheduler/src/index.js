const GITHUB_API_URL =
  "https://api.github.com/repos/jordychen0512-byte/rust-douyin-live-notify/actions/workflows/check-live.yml/dispatches";

export async function triggerMonitor(env, fetcher = fetch) {
  if (!env.GITHUB_TOKEN) {
    throw new Error("GITHUB_TOKEN secret is not configured");
  }

  for (let attempt = 1; attempt <= 2; attempt += 1) {
    let response;
    try {
      response = await fetcher(GITHUB_API_URL, {
        method: "POST",
        headers: {
          Accept: "application/vnd.github+json",
          Authorization: `Bearer ${env.GITHUB_TOKEN}`,
          "Content-Type": "application/json",
          "User-Agent": "rust-douyin-live-notify-scheduler",
          "X-GitHub-Api-Version": "2022-11-28",
        },
        body: JSON.stringify({ ref: "main" }),
        signal: AbortSignal.timeout(20000),
      });
    } catch (error) {
      if (attempt === 2) {
        throw new Error("GitHub dispatch network failure", { cause: error });
      }
      continue;
    }

    if (response.status === 204) {
      console.log("GitHub workflow dispatched successfully");
      return;
    }

    await response.text();
    if (response.status < 500 || attempt === 2) {
      throw new Error(`GitHub dispatch failed (${response.status})`);
    }
  }
}

export default {
  async scheduled(_controller, env, ctx) {
    ctx.waitUntil(triggerMonitor(env));
  },
};
