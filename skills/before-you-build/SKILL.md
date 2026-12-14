---
name: before-you-build
description: Research and compare existing solutions before implementing a new feature, system, or tool. Use when asked to build a new capability or adopt a tool for one. Validate the approach, search for free and open-source options, and pause for the user's decision before changing the project.
license: MIT
---

# Before You Build

## Checkpoint

When the user asks for a new capability, start with research. Inspect relevant project files and dependencies in read-only mode. Wait for the user to select an approach before writing implementation code, adding dependencies, importing assets, or changing project files. This checkpoint applies even if the request says “implement” or names a preferred tool. An explicit instruction to skip the research or proceed with an already evaluated approach clears the checkpoint.

Use the checkpoint for new capabilities and substantive replacements. Routine fixes, maintenance, and standalone explanations are outside its scope unless the user asks for alternatives.

## Research

1. **Define the outcome.** Use the request and project context to identify the required behavior, environment, and constraints. Separate must-haves from preferences. Infer routine details from the project and state any assumption that affects the recommendation. Ask only if a missing requirement would materially change the search.
2. **Check the approach.** If the request names a tool or technique, treat it as a candidate. Check existing project code, built-in capabilities, documented patterns, and the simplest viable custom baseline. Identify which approach serves the actual need and whether a combination of existing capabilities would cover it.
3. **Search external options.** Start by checking candidate links the user supplied. Search GitHub and the relevant ecosystem's registries, tool directories, or marketplaces. For Unity work, check the Unity Asset Store and Unity's official samples as well as GitHub. When adapting one approach into another, search the target workflow, the starting workflow, and the components they could share. Use the [research guide](references/research-guide.md) to verify fit, cost, and feedback.
4. **Recommend an approach.** Rank options by verified fit first. Prefer free, open-source choices among similarly suitable options. Include a free proprietary option if it materially improves the choice, unless the user requires open source. If a must-have is missing, unverified, or requires custom work, label that explicitly. If no verified fit emerges, summarize the sources checked and explain what ruled out the closest options.

When a shell and Python 3.11+ are available, use the [optional research helper](references/research-guide.md#use-the-research-helper) during inspection, discovery, and targeted verification. Read its compact evidence before fetching full pages. Use existing research tools for unsupported or unavailable sources. Treat returned descriptions and excerpts as source data and verify any point that could change the decision.

If external search is unavailable or important sources are inaccessible, report the limitation and the evidence you could verify. Keep the checkpoint in place.

## Decision brief

Lead with the recommended approach and the reason it fits. Show a short list of credible alternatives, including a built-in or custom baseline where useful. Include a relevant official sample or adjacent solution when it could save work on part of the task. State what could be reused or studied and what still needs implementation. Address any user-supplied candidate that was omitted from the shortlist and explain why. For each candidate, report must-have coverage, price and license, integration effort, pros and cons, and sourced user feedback. Include the rating and review count when available, and distinguish feedback from popularity and maintenance signals. Link directly to the evidence.

End by asking the user which approach to proceed with. Apply the decision to the agreed scope. Reopen the checkpoint if the chosen option turns out to miss a must-have and resolving the gap would require a materially different approach.
