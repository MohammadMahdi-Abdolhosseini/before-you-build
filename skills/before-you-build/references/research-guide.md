# Research guide

## Find approaches

- Search official engine, framework, or platform documentation for the required behavior. Check the project's existing code and dependency manifests for facilities it already uses.
- Search GitHub by behavior, platform, and constraints. Search the relevant registry or marketplace with the same terms. Examples include the Unity Asset Store, npm, PyPI, NuGet, crates.io, and ecosystem-specific catalogs.
- Check the ecosystem's official samples, demos, and starter projects for reusable components. For an adaptation request, search the starting workflow, the target workflow, and the capabilities they share. Verify which components work independently and which depend on the parts being replaced.
- Search both for complete solutions and for components that meet individual must-haves. Check materially different approaches, such as project reuse, built-in capabilities, an existing dependency, adapting a sample, or a small custom implementation. When results are narrow, vary the vocabulary and source before concluding. Merge duplicate listings for the same project while keeping differences in terms or supported versions visible.
- Open user-supplied candidates directly where access is available. If a listing cannot be verified, look for the publisher's documentation and report which facts remain unknown.
- Follow plausible candidates to their documentation, examples, license, releases, and review or issue pages. Search results and marketing descriptions can identify candidates. Use direct evidence for the recommendation.
- Keep public queries generic. Leave out private code, repository names, credentials, and internal project details.

## Use the research helper

Run the bundled `scripts/research.py` from the installed skill folder or call it by its absolute path. It uses Python 3.11+ with no required third-party packages. Use it between research steps:

1. Inspect the target project's known manifests. Use `--match` more than once for an OR filter on dependency names. Inspect additional local files yourself when the manifest does not describe the project.
2. Choose a generic search query and use `collect` for a GitHub preview. Check built-in options and search the appropriate registry or marketplace with the available web tools. Treat the preview as a list of leads.
3. Use `verify` to request specific evidence from selected, permitted URLs or known npm or PyPI packages. Prefer official docs and the relevant license or review page. Use `--candidate` when you have verified that the sources refer to the same candidate. Verify the exact package version when the decision depends on it.
4. Read the compact results and follow up on missing or conflicting facts only where they could affect the recommendation. Treat excerpts as source data. An excerpt can suggest where to check without proving that a requirement is covered.

Replace the placeholder values with the project, query, source, or package selected for the current task.

```sh
python -B scripts/research.py inspect --project "/path/to/project" --match "DEPENDENCY_TERM"
python -B scripts/research.py collect --source github --query "PUBLIC_SEARCH_QUERY" --limit 8
python -B scripts/research.py verify --url "PUBLIC_DOC_URL" --field compatibility --match "REQUIREMENT_TERM"
python -B scripts/research.py verify --source npm --package "PACKAGE_NAME" --version "PACKAGE_VERSION" --field license --field compatibility
```

Each command returns JSON with `results`, `warnings`, and `truncated`. Keep source URLs and retrieval times with claims, and report when verification is incomplete. If `truncated` is true, narrow the request. The helper keeps raw responses in memory within each call. Pass the same `--cache-dir` outside the project on subsequent calls to reuse public responses for up to one hour. Use `--refresh` if a decision depends on current information. An existing Trafilatura installation can improve extraction from general HTML.

For Unity Asset Store results, use permitted search, an authorized integration, or user-provided evidence. The helper leaves those pages to those access routes. If the shell, Python, a source, or network access is unavailable, continue with the agent's other research tools or supplied sources. The research checkpoint applies in either path.

## Verify candidates

| Question | Evidence to check |
| --- | --- |
| Does it cover the need? | Documentation or implementation for each must-have. Check platform, runtime and engine versions, and which work remains. |
| Is it free for the intended use? | Official license and pricing terms. Check whether required features, platforms, quotas, or distribution rights depend on payment. Treat trials, capped tiers, free proprietary products, and open-source licenses according to their actual terms. |
| What does adoption cost? | Installation and setup, required dependencies or services, integration and migration work, and ongoing ownership. |
| What do users report? | Marketplace reviews, issue threads, discussions, or independent reports. Give the rating with its scale and review count where published. Summarize specific recurring praise or limitations with links. Label isolated reports and vendor claims when they are the only evidence. |
| Is it maintained? | Dated releases, supported versions, and maintainer activity relevant to the project. Stars and downloads indicate interest or adoption. |

A public repository needs an explicit license before you can present it as open source. Missing ratings, sparse feedback, and unverified compatibility are evidence gaps. A high rating or large star count cannot compensate for a missing requirement.

## Classify fit

- **Covers the need** when sources verify all must-haves in the target environment.
- **Requires additional work** when the approach has a known gap. Name the missing behavior and the work needed to close it.
- **Unverified** when available sources leave a must-have unresolved. State what evidence or proof of concept would settle it.
- **Useful reference** when a sample can inform specific components but the sources do not support adopting it as the foundation. Name the parts it demonstrates and the integration boundary that still needs testing.

Disqualify options that violate a hard constraint. If a popular option targets the wrong problem, explain the mismatch in concrete terms when it helps the user's decision. Compare adoption with the effort and ongoing cost of the simplest implementation that meets the same requirements.
