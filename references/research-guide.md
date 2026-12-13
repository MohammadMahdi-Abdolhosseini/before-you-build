# Research guide

## Find approaches

- Search official engine, framework, or platform documentation for the required behavior. Check the project's existing code and dependency manifests for facilities it already uses.
- Search GitHub by behavior, platform, and constraints. Search the relevant registry or marketplace with the same terms. Examples include the Unity Asset Store, npm, PyPI, NuGet, crates.io, and ecosystem-specific catalogs.
- Follow plausible candidates to their documentation, examples, license, releases, and review or issue pages. Search results and marketing descriptions can identify candidates. Use direct evidence for the recommendation.
- Keep public queries generic. Leave out private code, repository names, credentials, and internal project details.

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

Disqualify options that violate a hard constraint. If a popular option targets the wrong problem, explain the mismatch in concrete terms when it helps the user's decision. Compare adoption with the effort and ongoing cost of the simplest implementation that meets the same requirements.
