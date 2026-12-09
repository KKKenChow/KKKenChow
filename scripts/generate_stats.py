#!/usr/bin/env python3
"""Generate a self-hosted GitHub stats card for the profile README.

No third-party services are used: the card is built from the public GitHub API
and committed to assets/stats.svg. The workflow passes GITHUB_TOKEN as GH_TOKEN
to raise the API rate limit.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

USER = "KKKenChow"
API = "https://api.github.com"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "stats.svg"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def api(path: str) -> object:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "KKKenChow-profile-stats",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    last_error: Exception | None = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(f"{API}{path}", headers=headers)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"GitHub API failed: {path}: {last_error}")


def main() -> int:
    try:
        user = api(f"/users/{USER}")
        repos = api(f"/users/{USER}/repos?per_page=100&sort=updated")
    except Exception as exc:  # keep the existing card instead of failing the job
        print(f"warning: {exc}", file=sys.stderr)
        return 0

    own = [repo for repo in repos if not repo.get("fork")]
    stars = sum(int(repo.get("stargazers_count") or 0) for repo in own)
    top = sorted(own, key=lambda repo: int(repo.get("stargazers_count") or 0), reverse=True)[:2]
    while len(top) < 2:
        top.append({"name": "—", "stargazers_count": 0})

    followers = int(user.get("followers") or 0)
    following = int(user.get("following") or 0)
    public_repos = int(user.get("public_repos") or 0)
    joined = str(user.get("created_at") or "")[:4] or "—"
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    max_stars = max(1, int(top[0].get("stargazers_count") or 0))
    bar1 = max(0, round(352 * int(top[0].get("stargazers_count") or 0) / max_stars))
    bar2 = max(0, round(352 * int(top[1].get("stargazers_count") or 0) / max_stars))

    repo1 = esc(top[0].get("name") or "—")
    repo2 = esc(top[1].get("name") or "—")
    stars1 = int(top[0].get("stargazers_count") or 0)
    stars2 = int(top[1].get("stargazers_count") or 0)

    desc = (
        f"{USER}: {stars} stars, {public_repos} public repositories, "
        f"{followers} followers, {following} following."
    )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="880" height="220" viewBox="0 0 880 220" fill="none" role="img" aria-labelledby="statsTitle statsDesc">
  <title id="statsTitle">{esc(USER)} · GitHub Stats</title>
  <desc id="statsDesc">{esc(desc)}</desc>

  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="880" y2="220" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#0b1020"/>
      <stop offset="1" stop-color="#0a0f1e"/>
    </linearGradient>
    <linearGradient id="topLine" x1="0" y1="0" x2="880" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#22d3ee" stop-opacity="0"/>
      <stop offset="0.18" stop-color="#22d3ee" stop-opacity="0.8"/>
      <stop offset="0.55" stop-color="#818cf8" stop-opacity="0.8"/>
      <stop offset="0.85" stop-color="#e879f9" stop-opacity="0.5"/>
      <stop offset="1" stop-color="#e879f9" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="fade" gradientUnits="userSpaceOnUse" cx="440" cy="110" r="520">
      <stop offset="0.4" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1.1" fill="#334155" opacity="0.5"/>
    </pattern>
    <clipPath id="cardClip"><rect x="1" y="1" width="878" height="218" rx="16"/></clipPath>
    <mask id="dotMask"><rect x="1" y="1" width="878" height="218" fill="url(#fade)"/></mask>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif; }}
      .mono {{ font-family: 'SFMono-Regular', Menlo, Consolas, 'Liberation Mono', monospace; }}
    </style>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect x="1" y="1" width="878" height="218" rx="16" fill="url(#bg)"/>
    <rect x="1" y="1" width="878" height="218" fill="url(#dots)" mask="url(#dotMask)"/>
    <rect x="1" y="1" width="878" height="2" fill="url(#topLine)"/>
    <rect x="1" y="1" width="878" height="218" rx="16" fill="none" stroke="#1e293b" stroke-width="1.5"/>

    <g class="mono">
      <path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12" fill="#64748b" transform="translate(28,22) scale(0.5)"/>
      <text x="48" y="35" fill="#94a3b8" font-size="12" font-weight="600" letter-spacing="2">GITHUB STATS</text>
      <text x="852" y="35" fill="#64748b" font-size="10" letter-spacing="1.2" text-anchor="end">MEMBER SINCE {esc(joined)}</text>
    </g>

    <line x1="470" y1="58" x2="470" y2="196" stroke="#1e293b"/>

    <g class="sans">
      <text x="28" y="100" fill="#22d3ee" font-size="30" font-weight="700">{stars}</text>
      <text x="28" y="120" class="mono" fill="#64748b" font-size="10" letter-spacing="1.2">TOTAL STARS</text>

      <text x="240" y="100" fill="#a78bfa" font-size="30" font-weight="700">{public_repos}</text>
      <text x="240" y="120" class="mono" fill="#64748b" font-size="10" letter-spacing="1.2">PUBLIC REPOS</text>

      <text x="28" y="166" fill="#34d399" font-size="30" font-weight="700">{followers}</text>
      <text x="28" y="186" class="mono" fill="#64748b" font-size="10" letter-spacing="1.2">FOLLOWERS</text>

      <text x="240" y="166" fill="#f472b6" font-size="30" font-weight="700">{following}</text>
      <text x="240" y="186" class="mono" fill="#64748b" font-size="10" letter-spacing="1.2">FOLLOWING</text>
    </g>

    <g class="mono">
      <text x="500" y="78" fill="#64748b" font-size="10" letter-spacing="1.5">TOP REPOS</text>
    </g>
    <text x="500" y="106" class="sans" fill="#e2e8f0" font-size="13" font-weight="600">{repo1}</text>
    <text x="852" y="106" class="mono" fill="#22d3ee" font-size="12" text-anchor="end">{stars1} ★</text>
    <rect x="500" y="116" width="352" height="6" rx="3" fill="#1e293b"/>
    <rect x="500" y="116" width="{bar1}" height="6" rx="3" fill="#22d3ee"/>

    <text x="500" y="154" class="sans" fill="#e2e8f0" font-size="13" font-weight="600">{repo2}</text>
    <text x="852" y="154" class="mono" fill="#a78bfa" font-size="12" text-anchor="end">{stars2} ★</text>
    <rect x="500" y="164" width="352" height="6" rx="3" fill="#1e293b"/>
    <rect x="500" y="164" width="{bar2}" height="6" rx="3" fill="#a78bfa"/>

    <text x="852" y="202" class="mono" fill="#475569" font-size="9" text-anchor="end">UPDATED {esc(updated)} · GITHUB API</text>
  </g>
</svg>
'''

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT} ({len(svg)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
