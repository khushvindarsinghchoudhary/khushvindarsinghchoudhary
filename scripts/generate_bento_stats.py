#!/usr/bin/env python3
"""Generate monochrome editorial Bento stats SVGs and refresh the OSS PR table."""

import datetime as dt
import html
import json
import math
import os
import re
import subprocess
import urllib.request
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USERNAME = os.environ.get("GITHUB_USERNAME", "khushvindarsinghchoudhary")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

REPO_NOTES = {
    "S-AI-Projects/write-yourself-a-git": "Git internals in literate Org-mode Python & Bash parity tests (`#63`–`#72`)",
    "tushaar-05/flowpilot": "Auth hashing, search bar, pagination trap & calendar UI fixes",
    "Antidoteprashant/Project-_Archon": "Navigation bar & registration layout fixes",
    "kartikktripathi/NovaStudios": "Floating Back-to-Top component & navigation UX",
    "avomaly/drake-site": "Album artwork assets & hover transparency styling",
}

GRAPHQL_QUERY = """
query($login: String!, $searchQuery: String!) {
  user(login: $login) {
    login
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        isFork
      }
    }
  }
  search(query: $searchQuery, type: ISSUE, first: 100) {
    nodes {
      ... on PullRequest {
        number
        title
        state
        merged
        additions
        deletions
        repository {
          nameWithOwner
        }
      }
    }
  }
}
"""


def get_token():
    if TOKEN:
        return TOKEN
    try:
        return subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    except Exception:
        raise RuntimeError("GITHUB_TOKEN or authenticated `gh` CLI is required.")


def graphql_fetch(token):
    payload = json.dumps({
        "query": GRAPHQL_QUERY,
        "variables": {
            "login": USERNAME,
            "searchQuery": f"author:{USERNAME} is:pr",
        },
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-profile-stats",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]


def compute_streaks(days):
    """Return (current_streak, longest_streak, active_days)."""
    ordered = sorted(days, key=lambda d: d["date"])
    longest = 0
    run = 0
    active = 0
    for d in ordered:
        if d["contributionCount"] > 0:
            active += 1
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0

    current = 0
    # Allow today to be 0 if user hasn't committed yet today
    idx = len(ordered) - 1
    if idx >= 0 and ordered[idx]["contributionCount"] == 0:
        idx -= 1
    while idx >= 0 and ordered[idx]["contributionCount"] > 0:
        current += 1
        idx -= 1
    return current, longest, active


def summarize_oss(pr_nodes):
    """Aggregate open & merged PRs across external repos."""
    repos = defaultdict(lambda: {"open": 0, "merged": 0, "additions": 0, "deletions": 0})
    for pr in pr_nodes:
        if not pr or "repository" not in pr:
            continue
        name = pr["repository"]["nameWithOwner"]
        if name.lower().startswith(f"{USERNAME.lower()}/"):
            continue
        if pr.get("merged"):
            repos[name]["merged"] += 1
            repos[name]["additions"] += pr.get("additions", 0)
            repos[name]["deletions"] += pr.get("deletions", 0)
        elif pr.get("state") == "OPEN":
            repos[name]["open"] += 1
            repos[name]["additions"] += pr.get("additions", 0)
            repos[name]["deletions"] += pr.get("deletions", 0)

    rows = sorted(
        repos.items(),
        key=lambda item: (-(item[1]["open"] + item[1]["merged"]), -item[1]["merged"], item[0].lower()),
    )
    return rows


def build_sparkline_bars(weekly_totals, palette):
    """Return SVG bars representing the last 52 weeks of contributions."""
    count = len(weekly_totals)
    max_val = max(weekly_totals) if weekly_totals else 1
    max_val = max(max_val, 1)
    chart_w = 816
    chart_h = 56
    gap = 4
    bar_w = (chart_w - gap * (count - 1)) / count
    bars = []
    for i, val in enumerate(weekly_totals):
        x = i * (bar_w + gap)
        if val == 0:
            h = 3
            fill = palette["bar_empty"]
        else:
            ratio = math.sqrt(val / max_val)
            h = max(8, round(ratio * chart_h, 1))
            if ratio >= 0.72:
                fill = palette["bar_high"]
            elif ratio >= 0.42:
                fill = palette["bar_mid"]
            else:
                fill = palette["bar_low"]
        y = chart_h - h
        bars.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" rx="2.5" fill="{fill}">'
            f'<title>Week {i + 1}: {val} contributions</title></rect>'
        )
    return "\n    ".join(bars)


def render_bento_svg(stats, palette, updated_label):
    bars_svg = build_sparkline_bars(stats["weekly_totals"], palette)
    streak_sub = f"{stats['active_days']} active days · {stats['current_streak']}d now"
    oss_total = stats["oss_open"] + stats["oss_merged"]
    oss_sub = f"{stats['oss_merged']} merged · {stats['oss_open']} open"
    repos_sub = f"{stats['own_repos']} original · {stats['stars']} stars"
    contrib_sub = f"{stats['commits']} commits · {stats['reviews']} rev"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 236" width="880" height="236" role="img" aria-label="GitHub Activity Bento Dashboard for {html.escape(USERNAME)}">
  <rect x="0.5" y="0.5" width="879" height="235" rx="14" fill="{palette['bg']}" stroke="{palette['border']}" stroke-width="1" />

  <!-- Header Strip -->
  <circle cx="30" cy="24" r="3" fill="{palette['accent_dot']}" />
  <text x="42" y="28" fill="{palette['muted']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="10.5" font-weight="500" letter-spacing="1.4">TELEMETRY · PAST 12 MONTHS</text>
  <text x="850" y="28" text-anchor="end" fill="{palette['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="10">UPDATED {html.escape(updated_label)}</text>
  <line x1="24" y1="42" x2="856" y2="42" stroke="{palette['border']}" stroke-width="1" />

  <!-- 4 Bento Metric Tiles -->
  <g transform="translate(24, 56)">
    <!-- Tile 1: Contributions -->
    <rect x="0" y="0" width="196" height="76" rx="10" fill="{palette['card']}" stroke="{palette['border']}" stroke-width="1" />
    <text x="16" y="22" fill="{palette['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" letter-spacing="1.1">CONTRIBUTIONS</text>
    <text x="16" y="50" fill="{palette['text']}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="25" font-weight="700">{stats['total_contributions']:,}</text>
    <text x="16" y="66" fill="{palette['muted']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5">{html.escape(contrib_sub)}</text>

    <!-- Tile 2: Streak -->
    <rect x="212" y="0" width="196" height="76" rx="10" fill="{palette['card']}" stroke="{palette['border']}" stroke-width="1" />
    <text x="228" y="22" fill="{palette['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" letter-spacing="1.1">LONGEST STREAK</text>
    <text x="228" y="50" fill="{palette['text']}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="25" font-weight="700">{stats['longest_streak']}d</text>
    <text x="228" y="66" fill="{palette['muted']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5">{html.escape(streak_sub)}</text>

    <!-- Tile 3: Open Source -->
    <rect x="424" y="0" width="196" height="76" rx="10" fill="{palette['card']}" stroke="{palette['border']}" stroke-width="1" />
    <text x="440" y="22" fill="{palette['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" letter-spacing="1.1">OPEN-SOURCE PRS</text>
    <text x="440" y="50" fill="{palette['text']}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="25" font-weight="700">{oss_total}</text>
    <text x="440" y="66" fill="{palette['muted']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5">{html.escape(oss_sub)}</text>

    <!-- Tile 4: Repositories -->
    <rect x="636" y="0" width="196" height="76" rx="10" fill="{palette['card']}" stroke="{palette['border']}" stroke-width="1" />
    <text x="652" y="22" fill="{palette['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" letter-spacing="1.1">PUBLIC REPOS</text>
    <text x="652" y="50" fill="{palette['text']}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="25" font-weight="700">{stats['public_repos']}</text>
    <text x="652" y="66" fill="{palette['muted']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5">{html.escape(repos_sub)}</text>
  </g>

  <!-- Weekly Cadence Sparkline -->
  <text x="32" y="156" fill="{palette['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" letter-spacing="1.1">WEEKLY CADENCE ({len(stats['weekly_totals'])} WEEKS)</text>
  <text x="848" y="156" text-anchor="end" fill="{palette['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5">PEAK {max(stats['weekly_totals']) if stats['weekly_totals'] else 0} / WK</text>
  <g transform="translate(32, 166)">
    {bars_svg}
  </g>
</svg>
"""


def render_oss_block(oss_rows):
    total_open = sum(d["open"] for _, d in oss_rows)
    total_merged = sum(d["merged"] for _, d in oss_rows)
    total_prs = total_open + total_merged
    total_add = sum(d["additions"] for _, d in oss_rows)
    total_del = sum(d["deletions"] for _, d in oss_rows)
    diff_encoded = f"%2B{total_add:,}%20%2F%20-{total_del:,}".replace(",", "%2C")

    lines = [
        "<!-- OSS-TRACKER:START -->",
        "### Open-Source Contributions",
        "",
        '<p align="left">',
        f'  <img src="https://img.shields.io/static/v1?label=TOTAL%20PRS&message={total_prs}&color=27272a&labelColor=09090b&style=flat-square&logo=github&logoColor=fafafa" alt="Total PRs" />',
        f'  <img src="https://img.shields.io/static/v1?label=MERGED&message={total_merged}&color=065f46&labelColor=09090b&style=flat-square&logo=git&logoColor=a7f3d0" alt="Merged PRs" />',
        f'  <img src="https://img.shields.io/static/v1?label=OPEN&message={total_open}&color=18181b&labelColor=09090b&style=flat-square&logo=github&logoColor=e4e4e7" alt="Open PRs" />',
        f'  <img src="https://img.shields.io/static/v1?label=DIFF&message={diff_encoded}&color=18181b&labelColor=09090b&style=flat-square" alt="Lines Contributed" />',
        "</p>",
        "",
        "| Repository | Open | Merged | Diff | Contributions |",
        "| :--- | :---: | :---: | :---: | :--- |",
    ]
    for repo, info in oss_rows:
        open_cell = (
            f"[{info['open']}](https://github.com/{repo}/pulls?q=is%3Apr+author%3A{USERNAME}+is%3Aopen)"
            if info["open"]
            else "—"
        )
        merged_cell = (
            f"[{info['merged']}](https://github.com/{repo}/pulls?q=is%3Apr+author%3A{USERNAME}+is%3Amerged)"
            if info["merged"]
            else "—"
        )
        diff_cell = f"`+{info['additions']:,} / -{info['deletions']:,}`"
        note = REPO_NOTES.get(repo, "Open-source pull requests")
        lines.append(f"| [**{repo}**](https://github.com/{repo}) | {open_cell} | {merged_cell} | {diff_cell} | {note} |")

    lines.append("<!-- OSS-TRACKER:END -->")
    return "\n".join(lines)


def update_readme_oss(readme_path, oss_block):
    with open(readme_path, "r", encoding="utf-8") as f:
        content = f.read()
    pattern = r"<!-- OSS-TRACKER:START -->.*?<!-- OSS-TRACKER:END -->"
    if not re.search(pattern, content, flags=re.S):
        return False
    updated = re.sub(pattern, oss_block, content, count=1, flags=re.S)
    if updated != content:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(updated)
        return True
    return False


def main():
    token = get_token()
    data = graphql_fetch(token)
    user = data["user"]
    contrib = user["contributionsCollection"]
    cal = contrib["contributionCalendar"]
    weeks = cal["weeks"]
    all_days = [d for w in weeks for d in w["contributionDays"]]
    weekly_totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    current_streak, longest_streak, active_days = compute_streaks(all_days)

    repo_nodes = user["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repo_nodes)
    own_repos = sum(1 for r in repo_nodes if not r["isFork"])

    oss_rows = summarize_oss(data["search"]["nodes"])
    oss_open = sum(d["open"] for _, d in oss_rows)
    oss_merged = sum(d["merged"] for _, d in oss_rows)

    stats = {
        "total_contributions": cal["totalContributions"],
        "commits": contrib["totalCommitContributions"],
        "prs": contrib["totalPullRequestContributions"],
        "reviews": contrib["totalPullRequestReviewContributions"],
        "public_repos": user["repositories"]["totalCount"],
        "own_repos": own_repos,
        "stars": stars,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "active_days": active_days,
        "weekly_totals": weekly_totals,
        "oss_open": oss_open,
        "oss_merged": oss_merged,
    }

    dark_palette = {
        "bg": "#09090b",
        "card": "#111114",
        "border": "#27272a",
        "text": "#fafafa",
        "muted": "#a1a1aa",
        "dim": "#71717a",
        "accent_dot": "#fafafa",
        "bar_empty": "#18181b",
        "bar_low": "#3f3f46",
        "bar_mid": "#a1a1aa",
        "bar_high": "#fafafa",
    }
    light_palette = {
        "bg": "#f5f4f0",
        "card": "#ffffff",
        "border": "#d4d4d8",
        "text": "#111113",
        "muted": "#52525b",
        "dim": "#71717a",
        "accent_dot": "#111113",
        "bar_empty": "#e4e4e7",
        "bar_low": "#a1a1aa",
        "bar_mid": "#52525b",
        "bar_high": "#111113",
    }

    updated_label = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y · UTC").upper()
    assets_dir = os.path.join(ROOT, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    with open(os.path.join(assets_dir, "stats-dark.svg"), "w", encoding="utf-8") as f:
        f.write(render_bento_svg(stats, dark_palette, updated_label))
    with open(os.path.join(assets_dir, "stats-light.svg"), "w", encoding="utf-8") as f:
        f.write(render_bento_svg(stats, light_palette, updated_label))

    changed = update_readme_oss(os.path.join(ROOT, "README.md"), render_oss_block(oss_rows))
    print(f"Generated stats SVGs for {USERNAME}: {stats['total_contributions']} contribs, {oss_open} open / {oss_merged} merged OSS PRs (README updated: {changed})")


if __name__ == "__main__":
    main()
