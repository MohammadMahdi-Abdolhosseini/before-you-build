# Assisted Research Implementation Plan

> **For agentic workers:** Use `superpowers:executing-plans` to implement and verify the tasks in order. Steps are tracked with checkboxes.

**Goal** Reduce model input tokens during Before You Build research while preserving source coverage, accurate recommendations, and the decision checkpoint.

**Architecture** The agent decides what to look for and which options deserve deeper research. An optional local helper runs between and during those decisions to inspect manifests, collect results, extract facts and excerpts, and return compact evidence. The existing instruction-only path remains available.

**Tech stack** Python 3.11+ for standard-library JSON and TOML parsing. GitHub REST for repository discovery, documented registry APIs for package metadata, and optional Apache-2.0 Trafilatura for extracting main text from permitted HTML.

**Spec** [Research workflow](#research-workflow) and [operating constraints](#global-constraints) in this plan.

## Research workflow

| Stage | Agent | Helper |
| --- | --- | --- |
| Understand the request | Identify the real problem, must-haves, target environment, and built-in options to check. | Read a short list of project manifests and return their relevant dependencies and versions. |
| Discover options | Choose public search terms and sources appropriate to the task. | Query GitHub, normalize and deduplicate results, and surface promising candidates with source links. |
| Gather evidence | Pick candidates and request specific facts, such as a minimum Unity version or a condition on commercial use. | Retrieve allowed docs, licenses, release metadata, and review sources in batches. Return only relevant fields and short excerpts. |
| Close gaps | Decide whether another source could change the recommendation. | Look up the missing facts without repeating completed requests. Flag conflicts, stale results, and budget limits. |
| Recommend | Explain fit and trade-offs, cite direct evidence, and wait for the user to choose. | Leave evidence available for inspection in the current research run. |

For the multiplayer example, local inspection would return the Unity version and installed multiplayer packages. The agent would decide whether the need is editor testing, session management, or synchronization. Once it chooses the relevant candidates, the helper would collect evidence only for those requirements. A missing compatibility note would trigger a targeted follow-up rather than another broad search.

## Global constraints

- The helper is optional, uses no model calls, and runs on explicitly selected sources. It neither installs packages nor changes project files. Use the existing research workflow when Python, network access, or a supported source is unavailable.
- Keep project inspection local. Public requests use agent-supplied public search terms or URLs. The helper sends no manifest contents, internal project names, local paths, or credentials to public sources.
- Use official APIs for structured data where available. Retrieve content only through permitted access. Generic HTML extraction receives URLs selected by the agent and follows no discovered links.
- Treat collected content as untrusted evidence. Return snippets as data with source URLs and do not execute page scripts or instructions. Limit network fetching to public HTTP(S), checking destinations again on redirects and rejecting local or private hosts.
- Return one bounded JSON document on stdout and send diagnostics to stderr. Keep full responses out of model context. Missing evidence is unknown. A failed request never counts as a negative finding.
- Bundle the same shared skill for Codex, Claude, and standalone installs. Do not fork the workflow by host.

## Files and interfaces

| File | Responsibility |
| --- | --- |
| `skills/before-you-build/scripts/research.py` | CLI, local inspection, candidate ordering, and bounded JSON output |
| `skills/before-you-build/scripts/sources.py` | GitHub, registry metadata, and permitted page adapters |
| `skills/before-you-build/scripts/fetch.py` | HTTP limits, errors, safe destinations, and research cache |
| `skills/before-you-build/SKILL.md` and `references/research-guide.md` | Route each stage to the helper or the existing manual path |
| `tests/test_research*.py` and `tests/fixtures/research/` | Offline CLI, source, and failure fixtures |
| `tests/fixtures/research/benchmark.md` | Paired prompts, baseline setup, scoring rules, and results |
| `README.md`, `CHANGELOG.md`, and `scripts/package_release.py` | User instructions, release notes, and package contents |

Proposed commands, run from the installed skill directory:

```sh
python scripts/research.py inspect --project /path/to/project
python scripts/research.py collect --source github --query "Unity multiplayer networking" --limit 8
python scripts/research.py verify --url https://example.com/docs --field compatibility
```

The JSON envelope has `schema_version`, `results`, `warnings`, and `truncated`. Each evidence record has a candidate ID, field, value or null, status (`observed`, `unknown`, or `conflict`), source URL or local manifest path, retrieval date, and optional excerpt. Supported evidence fields include license, release, platforms, compatibility, price, rating, review count, and feedback. Keep averages and counts distinct from stars and downloads.

Start with eight discovery results, up to three candidates for deep verification, up to two excerpts per candidate per round, and an 8 KiB stdout cap. These are tuning defaults. The agent can request another narrow round when the shortlist is inconclusive. Keep a truncation flag and source links so clipping rarely requires a blind second search.

## Review focus

- Results with matching names can be unrelated. Merge on a canonical repository or verified registry link and preserve each source's license and price.
- Licenses, compatibility, pricing, and ratings can differ between a Git repository and a packaged distribution. Keep both observations and flag the conflict.
- Request failures, JavaScript-only pages, and blocked sources must produce an explicit gap or fallback, never a made-up value.
- Redirects, malicious HTML, and oversized responses must leave the agent with bounded, inert evidence.
- The skill must remain usable in a host without shell access and must pause at the same decision point in either path.

## Implementation tasks

### 1. Add local inspection and a stable output format

- [ ] Add offline fixture tests for Unity `Packages/manifest.json` and `ProjectSettings/ProjectVersion.txt`, npm `package.json`, Python `pyproject.toml`, and a directory with no supported manifest.
- [ ] Implement `inspect_project(project: Path) -> dict` and wire the `inspect` command to the JSON envelope. Read known files directly and cap their size. Keep dependency names and versions, with source paths. Leave dependencies from unknown formats to the agent.
- [ ] Verify missing and malformed manifests produce warnings and partial results, and that stdout is valid JSON within budget.

### 2. Add GitHub discovery and transport

- [ ] Add fixture tests for duplicate URLs, archived projects, same-name projects with different owners, a rate limit, and redirects to non-public hosts.
- [ ] Implement `collect_github(query: str, limit: int, fetcher) -> list[dict]` against GitHub REST search. Normalize owner/repo, public URL, description, archive status, and available license metadata. Use official API results and expose popularity as context only.
- [ ] Implement `fetch_public(url: str, *, timeout: float, max_bytes: int) -> bytes` with bounded reads, deadlines, redirect validation, and actionable errors. Avoid retrying aggressively when the provider rate-limits the run.
- [ ] Wire `collect --source github`, verify the fixture cases, and run a live smoke check when network access permits.

### 3. Add targeted verification and caching

- [ ] Test malformed HTML, a bland result that lacks the requested fact, conflicting license evidence, a repeated URL, and a response exceeding the byte limit.
- [ ] Implement `verify_sources(urls: list[str], fields: list[str], fetcher) -> list[dict]`. Prefer structured data and explicit source metadata. Use Trafilatura only when available for document extraction. Keep the primary source before excerpts and leave qualitative interpretation to the agent.
- [ ] Use a temporary session cache by default. Allow an explicit cache directory to reuse permitted public responses across runs. Keep retrieval time, use per-source cache keys, and support forced refresh when a decision depends on current terms or versions.
- [ ] Confirm repeated verification in one run reuses fetches and that a missing price, rating, license, or platform remains unknown.

### 4. Cover registries, Unity, and marketplace discovery

- [ ] Add metadata verification for known npm and PyPI packages using their official JSON APIs. Map package IDs and versions to evidence records. Treat registry metadata as package-specific evidence.
- [ ] Add NuGet and crates.io only after a fixture-backed adapter demonstrates value on a benchmark prompt. The agent uses its existing search for discovery or verification on sources with no supported adapter.
- [ ] For Unity, check the project manifest first, then Unity package documentation, GitHub, and publisher documentation. Use an authorized Unity integration if one is available. The Asset Store remains a discovery source through permitted search access or user-provided evidence. A dedicated automated collector requires a supported access route. If a listing or its rating is unavailable, report the gap.
- [ ] Add tests showing marketplace and GitHub observations for the same project remain separately attributable, and a blocked marketplace leaves other research working.

### 5. Integrate with the skill and distribution

- [ ] Add a short routing rule to `SKILL.md`. Start with local inspection, collect where the helper supports the source, then verify only the selected evidence gaps. Keep manual steps in the guide so agents without the helper can follow the same process.
- [ ] Add read-only fixture scenarios for an agent with Python, one with web tools only, and one with supplied source excerpts only. In each scenario verify that the final decision brief preserves source links, unknowns, and the pause before implementation.
- [ ] Document optional setup, supported sources, and the fallback in the README. Check that release packaging includes the helper and excludes bytecode and cache artifacts. Validate one shared source against the installed Codex plugin, Claude marketplace structure, and standalone ZIP.

### 6. Measure, tune, and release

- [ ] Run paired research sessions with the current instruction-only skill and the helper enabled, using the same model, prompts, and source access. Include Unity multiplayer, a built-in solution, a popular near-match, an npm task, a PyPI task, and a no-verified-fit case. Run each mode more than once if live search results differ.
- [ ] Record model input tokens, tool-output size, tool calls, elapsed time, verified coverage of must-haves, citation validity, viable options missed, and whether the agent paused. Track cache hits separately so warm-cache results do not mask cold-run cost.
- [ ] Treat a 25% reduction in median input tokens as the initial target. Ship only if every paired case still honors the checkpoint and the helper introduces no unsupported fit claims or missed viable options in the benchmark. If the target is missed, retain the workflow and adjust what gets collected or forwarded before adding sources.
- [ ] After the checks pass, update both plugin manifests and the changelog together. Build the two ZIPs through the existing release workflow and verify their contents on GitHub.

## Source references

- [GitHub REST search](https://docs.github.com/en/rest/search/search)
- [Trafilatura extraction documentation](https://trafilatura.readthedocs.io/en/stable/)
- [npm Registry API](https://api-docs.npmjs.com/)
- [PyPI JSON API](https://docs.pypi.org/api/json/)
- [Unity Asset Store terms](https://unity.com/legal/as-terms) and [Unity Terms of Service](https://unity.com/legal/terms-of-service)
