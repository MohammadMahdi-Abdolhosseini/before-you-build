# Contributing

When reporting a weak recommendation, include a sanitized prompt, the target stack and must-haves, the recommendation you saw, and links to any evidence the agent missed. Issues can also cover cases where the agent started implementation before you selected an approach.

Keep the workflow in [SKILL.md](skills/before-you-build/SKILL.md) and detailed evaluation guidance in the [research guide](skills/before-you-build/references/research-guide.md). The Claude plugin, Codex plugin, and standalone installs use this same skill folder. Keep the two plugin manifest versions in sync when releasing. Generalize fixes into research rules that apply across projects. Keep specific user requests and their answers out of the shipped skill instructions and reference guide.

Before submitting a change, try it on a prompt that exercises the changed rule. For changes to the decision checkpoint or fit criteria, cover these cases as relevant:

| Scenario | Expected behavior |
| --- | --- |
| A requested Unity asset is oversized for a settings screen | Check existing code and built-in options, search GitHub and the Asset Store, explain the fit, and pause. |
| A popular library misses a required target platform | Identify the gap, cite the evidence, and omit it from the exact-fit shortlist. |
| An official sample covers one part of an adaptation request | Surface the sample, explain which parts can be reused or studied, and identify the remaining work. |
| No match can be verified | State what was checked, mark unresolved requirements, and pause before implementing. |
| The user explicitly skips research | Proceed with the chosen scope. |

## Releases

Update the version in both plugin manifests and add a matching entry to [CHANGELOG.md](CHANGELOG.md). Run `python scripts/package_release.py <output-directory>` to check the standalone and Codex ZIPs locally. When the version change reaches `main`, the [release workflow](.github/workflows/release.yml) packages that commit and publishes the versioned GitHub release. The workflow can also be run manually from `main`.
