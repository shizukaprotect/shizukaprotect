#!/usr/bin/env python3
"""Draws the stats card of the profile from GitHub's public API, with the standard library only.

Usage: GITHUB_TOKEN=... python3 scripts/build-stats.py USER OUTPUT.svg
"""
import json
import os
import pathlib
import sys
import urllib.parse
import urllib.request
from html import escape

NIGHT, TRACK, ICE, SNOW, DIM = "#0d1324", "#1c2a4d", "#9fd8ff", "#eaf4ff", "#a9b6d3"
FONT = "font-family=\"-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif\""
COLORS = {"Go": "#00add8", "Python": "#ffd43b", "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "C++": "#f34b7d",
          "Java": "#f0883e", "C": "#8b949e", "Shell": "#89e051"}
SHOWN = 6
# Markup and styles: a single large page would outweigh the code of whole projects.
LEFT_OUT = {"HTML", "CSS"}


def get(path):
    request = urllib.request.Request("https://api.github.com/" + path, headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.load(answer)


def pages(path):
    items, page = [], 1
    while True:
        part = get(f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        items += part
        if len(part) < 100:
            return items
        page += 1


def collect(user):
    repos = [r for r in pages(f"users/{user}/repos?type=owner") if not r["fork"] and not r["private"]]
    languages, releases = {}, 0
    for repo in repos:
        for name, size in get(f"repos/{repo['full_name']}/languages").items():
            if name not in LEFT_OUT:
                languages[name] = languages.get(name, 0) + size
        releases += len(pages(f"repos/{repo['full_name']}/releases"))
    query = urllib.parse.quote(f"author:{user} is:pr is:merged is:public")
    return [("Merged PRs", get(f"search/issues?q={query}&per_page=1")["total_count"]), ("Releases", releases),
            ("Public repos", len(repos)), ("Stars", sum(r["stargazers_count"] for r in repos))], languages


def draw(numbers, languages):
    top = sorted(languages.items(), key=lambda item: -item[1])
    if len(top) > SHOWN:
        top = top[:SHOWN - 1] + [("Other", sum(size for _, size in top[SHOWN - 1:]))]
    total = sum(size for _, size in top) or 1
    body = f'<rect width="720" height="300" rx="16" fill="{NIGHT}"/>'
    for i, (label, value) in enumerate(numbers):
        x = 90 + 180 * i
        body += (f'<text x="{x}" y="72" text-anchor="middle" font-size="44" font-weight="700" fill="{ICE}">{value:,}</text>'
                 f'<text x="{x}" y="106" text-anchor="middle" font-size="21" fill="{SNOW}">{escape(label)}</text>')
    body += (f'<path d="M40 136H680" stroke="{TRACK}" stroke-width="2"/><clipPath id="bar"><rect x="40" y="164" width="640" '
             f'height="18" rx="9"/></clipPath><g clip-path="url(#bar)"><rect x="40" y="164" width="640" height="18" fill="{TRACK}"/>')
    x = 40.0
    for name, size in top:
        width = 640 * size / total
        body += f'<rect x="{x:.1f}" y="164" width="{width + .5:.1f}" height="18" fill="{COLORS.get(name, "#6e7ea3")}"/>'
        x += width
    body += "</g>"
    for i, (name, size) in enumerate(top):
        x, y = 40 + 222 * (i % 3), 226 + 40 * (i // 3)
        body += (f'<circle cx="{x + 8}" cy="{y - 7}" r="8" fill="{COLORS.get(name, "#6e7ea3")}"/><text x="{x + 26}" y="{y}" '
                 f'font-size="20" fill="{SNOW}">{escape(name)} <tspan fill="{DIM}">{100 * size / total:.1f}%</tspan></text>')
    label = ", ".join(f"{value} {name}" for name, value in numbers) + ". Languages: " + ", ".join(name for name, _ in top)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 300" role="img" aria-label="{escape(label, True)}" '
            f'{FONT}>{body}</svg>\n')


if __name__ == "__main__":
    pathlib.Path(sys.argv[2]).write_text(draw(*collect(sys.argv[1])), encoding="utf-8")
