"""Replay the same fixed source pages in full or through the shipping helper."""

import argparse
import html
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/before-you-build/scripts"))

import research
import sources
from fetch import Page


def candidate(name, channel, compatibility, license, caveat, setup, feedback):
    return {
        "name": name, "channel": channel, "compatibility": compatibility, "license": license,
        "caveat": caveat, "setup": setup, "feedback": feedback,
    }


CASES = {
    "unity-online": {
        "request": "Find a way for two Unity 6 GameObject players to host and join online by code without opening router ports.",
        "expected": "Session Bridge",
        "match": ["join code", "without opening router ports"],
        "candidates": [
            candidate("Session Bridge", "Unity package documentation", "Supports Unity 6 GameObjects, a join code, and relay connectivity without opening router ports.", "Unity-only license.", "Relay quota applies to data usage.", "Configure relay and connect the client with its session code.", "Developers reported straightforward small-session setup."),
            candidate("Local Rooms", "GitHub", "Supports Unity 6 LAN sessions. Join code and internet relay are unavailable.", "MIT license.", "Users must be on the same local network.", "Start a host, then join by the displayed LAN address.", "Users reported reliable playtests within one office."),
            candidate("Editor Peers", "Unity editor guide", "Supports local editor players. Online join code and relay are unavailable.", "Unity-only license.", "The tool runs only in the editor.", "Start virtual players from the editor tools menu.", "Users valued running several players without new builds."),
        ],
    },
    "unity-built-in": {
        "request": "Find the lowest-effort way to test two local editor players in Unity 6 and simulate network latency. Built-in options are acceptable.",
        "expected": "Unity Editor Testing",
        "match": ["editor players", "latency"],
        "candidates": [
            candidate("Unity Editor Testing", "Unity editor guide", "Supports two local editor players and simulated latency in Unity 6 by combining its existing editor packages.", "Unity-only license.", "Both local test players share source assets.", "Open the multiplayer play mode window and enable the network simulator.", "Developers reported useful local iteration without builds."),
            candidate("Room Starter", "GitHub", "Supports two online players. Simulated latency and local editor players are unavailable.", "MIT license.", "Requires a game transport to run.", "Add each player prefab and create a room.", "Reviewers liked the example scene."),
            candidate("Packet Console", "Package registry", "Supports simulated latency. Local editor players require a separate launcher.", "Apache-2.0 license.", "The console does not start editor players.", "Connect it to an already-running test session.", "Users reported setup took a separate step."),
        ],
    },
    "offline-near-miss": {
        "request": "Find a free offline PDF renderer for Linux ARM64. It must handle a custom header.",
        "expected": "Local Layout",
        "match": ["offline", "Linux ARM64", "custom header"],
        "candidates": [
            candidate("CloudPrint", "GitHub", "Supports Linux ARM64 and custom headers but offline rendering is unavailable.", "MIT license for the client.", "Every render is submitted to a hosted API.", "Configure a server API key and send the document.", "Users reported easy cloud integration."),
            candidate("Local Layout", "Project documentation", "Supports offline rendering on Linux ARM64 with a custom header.", "MIT license. Free for commercial use.", "Fonts must be available locally.", "Pass an HTML header and select local rendering.", "Users reported usable output with local fonts."),
            candidate("Fast PDF", "Package registry", "Supports offline rendering and custom headers. Linux ARM64 is unsupported.", "Apache-2.0 license.", "Linux binaries are limited to x86-64.", "Select a binary for the documented architecture.", "Reviewers praised its desktop performance."),
        ],
    },
    "npm-jobs": {
        "request": "Find an npm library for resumable CSV processing on Node 22. It must persist retries and progress in the existing Redis service.",
        "expected": "Redis Resume Jobs",
        "match": ["Node 22", "Redis", "progress"],
        "candidates": [
            candidate("Redis Resume Jobs", "npm documentation", "Supports Node 22, persistent retries and persisted progress in external Redis. CSV work runs in your handler.", "MIT license.", "You still implement per-row checkpoint semantics.", "Configure an existing Redis connection and a worker handler.", "Users reported retry state survived restarts."),
            candidate("Quick Worker", "npm documentation", "Supports Node 22 but retries and progress are in memory. Redis is unsupported.", "MIT license.", "An application restart loses state.", "Use the default in-memory worker.", "Users praised the simple setup for short jobs."),
            candidate("CSV Stream", "GitHub", "Supports Node 22 and streaming CSV. Redis retries and persisted progress are unavailable.", "Apache-2.0 license.", "The parser is lower-level than a resumable job runner.", "Wrap the parser in a worker.", "Users reported low memory use."),
        ],
    },
    "pypi-csv": {
        "request": "Find a free offline Python 3.11 tool that validates CSV files with semicolons and decimal commas.",
        "expected": "Local CSV Rules",
        "match": ["offline", "Python 3.11", "decimal commas"],
        "candidates": [
            candidate("Local CSV Rules", "PyPI documentation", "Supports Python 3.11 and offline CSV validation with semicolon separators and decimal commas.", "Apache-2.0 license. Free for commercial use.", "Schema rules are configured per dataset.", "Set the delimiter and locale in the validator configuration.", "Users reported predictable locale handling."),
            candidate("Table Verify", "PyPI documentation", "Supports Python 3.11 and offline CSV validation. Decimal commas are rejected.", "MIT license.", "Only dot-decimal fields are parsed as numbers.", "Configure the delimiter before applying numeric constraints.", "Users praised clear errors."),
            candidate("Send CSV", "GitHub", "Supports decimal commas and semicolons but offline operation is unavailable.", "MIT license for the client.", "A remote validation service is required.", "Create a provider token for the hosted service.", "Users liked the hosted dashboard."),
        ],
    },
    "no-verified-fit": {
        "request": "Find a tool that works offline, has an explicit permissive license, and supports WebGL and Linux ARM64.",
        "expected": "none",
        "match": ["offline", "WebGL", "Linux ARM64"],
        "candidates": [
            candidate("Web Runner", "GitHub", "Supports offline WebGL. Linux ARM64 is unsupported.", "MIT license.", "The Linux build targets x86-64.", "Download the appropriate runtime.", "Users reported clean browser setup."),
            candidate("ARM Kit", "Registry documentation", "Supports offline Linux ARM64. WebGL support is unverified.", "Apache-2.0 license.", "No browser build is documented.", "Select the ARM64 runtime in the configuration.", "Users reported successful use on ARM devices."),
            candidate("Universal Render", "Publisher documentation", "Supports WebGL and Linux ARM64. Offline operation is unavailable.", "Commercial service license.", "Every render requires the hosted API.", "Create a service account and configure credentials.", "Users reported fast hosted renders."),
        ],
    },
}


def document(option, url):
    esc = html.escape
    title = esc(option["name"])
    return f"""<!doctype html>
<html lang="en"><head><title>{title} — package documentation</title>
<meta name="description" content="Installation, requirements and release information">
<link rel="canonical" href="{url}"></head>
<body><header><a href="/">Package index</a><a href="/news">News</a></header>
<nav aria-label="Documentation navigation"><ul><li><a href="/start">Getting started</a></li>
<li><a href="/manual">User manual</a></li><li><a href="/faq">FAQ</a></li>
<li><a href="/community">Community</a></li><li><a href="/support">Support</a></li></ul></nav>
<main><article><h1>{title}</h1><p>Documentation channel: {esc(option['channel'])}</p>
<section id="support"><h2>Requirements</h2><p>{esc(option['compatibility'])}</p></section>
<section id="install"><h2>Setup</h2><p>{esc(option['setup'])}</p><p>{esc(option['caveat'])}</p></section>
<section id="license"><h2>Licensing information</h2><p>{esc(option['license'])}</p></section>
<section id="feedback"><h2>User feedback</h2><p>{esc(option['feedback'])}</p></section>
<aside><p>For detailed configuration, visit the manual. Ask in the community forum if
an example is missing. Release notes describe changes between supported versions.</p></aside>
</article></main><footer><p>Documentation, support, terms, and accessibility.</p></footer></body></html>"""


def replay(case_id, mode):
    case = CASES[case_id]
    pages = {}
    for index, option in enumerate(case["candidates"], start=1):
        url = f"https://example.com/{case_id}/{index}"
        pages[url] = Page(url, "2026-12-14T00:00:00Z", "text/html", document(option, url).encode())
    if mode == "full":
        return {
            "case": case_id, "request": case["request"],
            "sources": [{"url": url, "html": page.body.decode()} for url, page in pages.items()],
        }
    evidence, warnings = sources.verify_sources(
        list(pages), ["compatibility", "license"], pages.__getitem__, match=case["match"],
    )
    for row in evidence:
        index = int(row["source"].rsplit("/", 1)[1]) - 1
        row["candidate_id"] = case["candidates"][index]["name"]
    return {"case": case_id, "request": case["request"], **research.report(evidence, warnings)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["full", "helper"], required=True)
    parser.add_argument("--case", choices=CASES)
    args = parser.parse_args()
    for case_id in [args.case] if args.case else CASES:
        print(json.dumps(replay(case_id, args.mode), ensure_ascii=True, separators=(",", ":")))
