# Before You Build

**Research existing solutions before writing the first line of implementation.**

Before You Build checks whether your project already has a suitable solution, looks for free and open-source options, and gives you a sourced recommendation before making changes. It uses the open Agent Skills format for Claude Code, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Codex, and other compatible agents. [Agent Skills specification](https://agentskills.io/specification)

[Install](#install) · [Usage](#usage) · [Use as a prompt](#use-as-a-prompt) · [Contributing](CONTRIBUTING.md) · [MIT License](LICENSE)

## How it works

1. **Define the need.** Identify the outcome, must-haves, and project constraints.
2. **Compare solutions.** Check existing code, built-in features, established approaches, and the simplest custom implementation. Search GitHub and relevant registries or marketplaces, including the Unity Asset Store for Unity projects.
3. **Verify the shortlist.** Check each candidate against the actual requirements and verify cost, license, compatibility, and user feedback.
4. **Choose a direction.** Review the recommendation and decide whether to reuse, adopt, or build. The agent waits for that decision even when it finds no suitable external option.

## Install

### Codex plugin

From the local checkout, register the repository marketplace.

```sh
codex plugin marketplace add .
```

In the Codex desktop app, open **Plugins**, select the **Before You Build** marketplace, and install **Before You Build**. [Codex plugin marketplaces](https://developers.openai.com/plugins/build/plugins#build-your-own-curated-plugin-list)

To install from the Codex CLI after registering the marketplace, run `codex plugin add before-you-build@before-you-build`.

### Claude plugin

To install from a local checkout, run these commands from the repository root.

```sh
claude plugin marketplace add .
claude plugin install before-you-build@before-you-build
```

In Claude Code, run `/before-you-build:before-you-build` to invoke the bundled skill. [Claude Code marketplace instructions](https://code.claude.com/docs/en/plugins/create-marketplace)

Once the repository is hosted on GitHub, open **Plugins → Add → Add marketplace → Add from a repository** in Claude and enter `OWNER/before-you-build`. Then select **Before You Build** to install it. [Claude Plugins instructions](https://support.claude.com/en/articles/13837440-use-plugins-in-claude)

### Standalone skill

Run this from the project where you want to use the skill. Replace `../before-you-build` with the path to your checkout. The Skills CLI lets you select which detected agents to install it for. [Skills CLI installation reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add)

```sh
npx skills add ../before-you-build --skill before-you-build
```

Add `--agent` to select specific agents. Add `--global` to install for your user account across projects. [Agent names and install locations](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

```sh
npx skills add ../before-you-build --skill before-you-build --agent claude-code cursor github-copilot
```

For manual installation, copy [skills/before-you-build/](skills/before-you-build/) into your agent's skills directory. The workflow uses the agent's available project-reading and web-search tools.

## Usage

Ask for **Before You Build** by name, or select `before-you-build` from your agent's skill picker or command menu if it has one. Agents that match skills to requests can also select it automatically.

> Use Before You Build to find the simplest way to save graphics settings between launches in this Unity project. Check what's already available and wait for my decision.

> Use Before You Build to evaluate resumable CSV imports in this web app. Check whether an existing job tool would cover retries and progress reporting on our current stack.

If you've already chosen an approach and want to proceed immediately, say “Skip the research checkpoint.”

## Use as a prompt

If your agent can't load skills, attach or paste [SKILL.md](skills/before-you-build/SKILL.md) and the [research guide](skills/before-you-build/references/research-guide.md), then ask it to follow them. For a shorter version, paste this before your task or save it in the agent's persistent instructions if supported.

> Before implementing a new feature, system, or tool, identify my must-haves and check whether my proposed approach fits them. Look for an existing solution in the project and its built-in capabilities. Search GitHub and relevant package registries or marketplaces for free and open-source options, including the Unity Asset Store for Unity work. Compare credible options with the simplest custom approach. Cite evidence for fit, costs, licenses, and recurring user feedback. Include review scores with review counts when available, and flag anything you couldn't verify. Recommend an approach and wait for my decision before changing files, installing dependencies, or implementing anything, even if you find no fit.

If the agent lacks web access, give it relevant documentation, product listings, or reviews so it has evidence to compare.

## What you get

- A recommendation tied to the project's must-haves, with any assumption that affects the decision.
- A shortlist with pros, cons, license, cost, integration effort, and direct evidence for fit.
- Review scores with review counts where available, plus specific praise or complaints from users.
- A clear account of missing or unverified requirements when no option fully fits.

The workflow lives in [SKILL.md](skills/before-you-build/SKILL.md). The [research guide](skills/before-you-build/references/research-guide.md) defines how to evaluate evidence.
