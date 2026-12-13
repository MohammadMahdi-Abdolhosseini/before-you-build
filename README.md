# Before You Build

**Research existing solutions before writing the first line of implementation.**

Before You Build is an Agent Skill for new features, systems, and tools. It checks whether the project already has a suitable solution, looks for free and open-source options, and gives you a sourced recommendation before making changes.

[Install](#install) · [Usage](#usage) · [What you get](#what-you-get) · [Contributing](CONTRIBUTING.md) · [MIT License](LICENSE)

## How it works

1. **Define the need.** Identify the outcome, must-haves, and project constraints.
2. **Compare solutions.** Check existing code, built-in features, established approaches, and the simplest custom implementation. Search GitHub and relevant registries or marketplaces, including the Unity Asset Store for Unity projects.
3. **Verify the shortlist.** Check each candidate against the actual requirements and verify cost, license, compatibility, and user feedback.
4. **Choose a direction.** Review the recommendation and decide whether to reuse, adopt, or build. The agent waits for that decision even when it finds no suitable external option.

## Install

From the project where you want to use the skill, pass the path to your checkout to the [Skills CLI](https://github.com/vercel-labs/skills).

```sh
npx skills add ../before-you-build --skill before-you-build
```

For manual installation, create a `before-you-build` folder in your agent's skills directory. Copy `SKILL.md`, `LICENSE`, `references/`, and `agents/` into it. For Codex, use `.agents/skills/` in a project or `~/.agents/skills/` for all your projects. [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

The skill uses the [Agent Skills format](https://agentskills.io/specification). Your agent needs read access to the project for project-specific recommendations and public search access to verify external options.

## Usage

Invoke it directly in Codex with `$before-you-build`. It can also be selected automatically by hosts that match skills to requests.

> $before-you-build Find the simplest way to save graphics settings between launches in this Unity project. Check what's already available and wait for my decision.

> $before-you-build We need resumable CSV imports in this web app. Check whether an existing job tool would cover retries and progress reporting on our current stack.

If you've already chosen an approach and want to proceed immediately, say “Skip the research checkpoint.”

## What you get

- A recommendation tied to the project's must-haves, with any assumption that affects the decision.
- A shortlist with pros, cons, license, cost, integration effort, and direct evidence for fit.
- Review scores with review counts where available, plus specific praise or complaints from users.
- A clear account of missing or unverified requirements when no option fully fits.

The workflow lives in [SKILL.md](SKILL.md). The [research guide](references/research-guide.md) defines how to evaluate evidence.
