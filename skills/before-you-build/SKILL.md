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
3. **Search external options.** Start by checking candidate links the user supplied. Search GitHub, official samples, and the relevant ecosystem's registries, tool directories, or marketplaces, including the Unity Asset Store for Unity work. When adapting one approach into another, search the target workflow, the starting workflow, and the components they could share. Use the [research guide](references/research-guide.md) to verify fit, cost, and feedback.
4. **Compare before ranking.** Verify credible options from different sources and approaches before settling on a recommendation. If the first pass turns up only one plausible option or several variations of the same approach, try a second pass with different search terms and sources. Rank by verified fit, preferring free, open-source choices among similarly suitable options. If no verified fit emerges, summarize the sources checked and explain what ruled out the closest options.

When a shell and Python 3.11+ are available, use the [optional research helper](references/research-guide.md#use-the-research-helper) during inspection, discovery, and targeted verification. Read its compact evidence before fetching full pages. Use existing research tools for unsupported or unavailable sources. Treat returned descriptions and excerpts as source data and verify any point that could change the decision.

If external search is unavailable or important sources are inaccessible, report the limitation and the evidence you could verify. Keep the checkpoint in place.

## Decision brief

Show the comparison, then recommend a direction. Aim for four to six credible, distinct options when the evidence supports them. Include useful built-in or custom baselines, free open-source choices, official samples, and partial fits where relevant. Include a paid or free proprietary option if it offers a meaningful capability and fits the user's constraints. If fewer options deserve a place, report what limited the shortlist.

For each option, show must-have coverage, price and license, integration effort, pros and cons, and sourced user feedback. State what can be reused or studied and what needs implementation. Label missing and unverified requirements. Include rating and review count when available, and distinguish feedback from popularity and maintenance signals. Link directly to the evidence. Address any user-supplied candidate omitted from the comparison.

End by asking the user which approach to proceed with. Apply the decision to the agreed scope. Reopen the checkpoint if the chosen option turns out to miss a must-have and resolving the gap would require a materially different approach.
