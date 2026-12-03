"""Generate a human-readable GitHub Release from verified native archive metadata.

Expanded: platform matrix, download table and first-run instructions.
Collapsed: larger API, Telegram and security details. No unverifiable changelog.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def size_mib(n: int) -> str:
    return f"{n / 1048576:.1f} MiB"


def render(m: dict) -> str:
    tag, version, repo = m["release_tag"], m["version"], m["repository"]
    origin = f"https://github.com/{repo}"
    archives = m["artifacts"]
    platforms = {(x["platform"], x["architecture"]) for x in archives}
    assert platforms == {
        ("windows", "x64"),
        ("linux", "x64"),
        ("linux", "arm64"),
        ("macos", "x64"),
        ("macos", "arm64"),
    }, "Release is missing one or more native platforms"
    lines = [
        f"# anime-db-bot {tag}",
        "",
        "**Production-ready release files**, with five smoke-tested native archives, "
        "versioned Docker images, checksums and machine-readable metadata.",
        "",
        "| Delivery | Platforms |",
        "| --- | --- |",
        "| Native archives | Windows x64, Linux x64/arm64, macOS Intel/Apple Silicon |",
        f"| Docker | `ghcr.io/{repo}:{version}` — amd64/arm64 |",
        f"| Jikan companion | `ghcr.io/{repo}-jikan:{version}` — amd64/arm64 |",
        "| Integrity | SHA-256 + release manifest |",
        "",
        "## Download",
        "",
        "| Platform | Release asset | Size |",
        "| --- | --- | ---: |",
    ]
    for item in sorted(archives, key=lambda a: (a["platform"], a["architecture"])):
        name = item["name"]
        lines.append(
            f"| {item['platform'].title()} {item['architecture']} | "
            f"[{name}]({origin}/releases/download/{tag}/{name}) | "
            f"{size_mib(int(item['size']))} |"
        )
    checksums = m["checksums"]["name"]
    lines.extend(
        [
            "",
            f"Use [GitHub Releases]({origin}/releases/tag/{tag}), not expiring Actions artifacts. "
            f"Verify with [{checksums}]({origin}/releases/download/{tag}/{checksums}) "
            f"and [manifest.json]({origin}/releases/download/{tag}/manifest.json). "
            "GitHub itself provides the standard source-code ZIP/TAR.GZ downloads.",
            "",
            "## Getting started",
            "",
            "Run the native executable interactively or use the `run`, `start`, `stop`, "
            "`restart`, `status`, `init`, `check`, `doctor`, `console` and `cli` commands. "
            "Use `--help` for flags. The first launch prepares configuration templates; "
            "set `BOT_TOKEN` to enable Telegram polling.",
            "",
            "Docker example:",
            "",
            "```bash",
            f"docker run -d --name anime-db-bot --restart unless-stopped -e BOT_TOKEN=YOUR_TOKEN "
            f"-v anime-db-bot-data:/data ghcr.io/{repo}:{version}",
            "```",
            "",
            "API-only mode is supported for native binaries and Docker; API can also run "
            "alongside Telegram. See the [API guide]("
            + origin
            + "/blob/main/docs/api.md) "
            "and [runtime guide](" + origin + "/blob/main/docs/releases.md).",
            "",
            "## Included functionality",
            "",
            "Anime discovery and detail views, independent provider data, REST `/api/v1` "
            "with OpenAPI 3.1, GraphQL `/graphql`, related works, staff/voice actors, "
            "and the separately configurable Wikipedia reader.",
            "",
            "<details>",
            "<summary>REST/GraphQL, aggregation and source-native data</summary>",
            "",
            "- Independent source-specific searches, IDs, people, episodes, timestamps, media and relationships.",
            "- Bounded asynchronous mapping and maintenance jobs with queryable status.",
            "- Raw provider JSON/XML via supported raw-wire methods; quotas and source protections apply.",
            "- Read/admin API keys, configurable HTTP security, quotas and CORS.",
            "",
            "</details>",
            "",
            "<details>",
            "<summary>Telegram and Wikipedia functions</summary>",
            "",
            "- Wikipedia language follows global bot settings; prose, safe links and Japanese writing checks are preserved.",
            "- Cross-chapter navigation and pagination only when Telegram message limits require it.",
            "- Wikipedia clean/raw mode is stored independently of the anime aggregator.",
            "- Localized detail actions and related-title navigation.",
            "",
            "</details>",
            "",
            "<details>",
            "<summary>Security, platform limitations and reproducibility</summary>",
            "",
            "- Keep credentials, runtime data and caches outside packaged binaries.",
            "- Images support linux/amd64 and linux/arm64. Pin a Docker digest for fully reproducible deployment.",
            "- Unsigned/not-notarized native binaries may require operating-system approval.",
            f"- Source revision: `{m['source_commit']}`. Actual sizes and SHA-256 hashes are in `manifest.json`.",
            "- The listed features describe this release's capabilities; they are not unverified claims about changes since the previous tag.",
            "",
            "</details>",
            "",
            "More: [configuration](" + origin + "/blob/main/docs/configuration.md), "
            "[Wikipedia reader](" + origin + "/blob/main/docs/wikipedia.md).",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create release notes from the verified manifest"
    )
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    content = render(json.loads(args.manifest.read_text("utf-8")))
    args.output.write_text(content, encoding="utf-8")
    print(f"Generated {args.output} ({len(content)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
