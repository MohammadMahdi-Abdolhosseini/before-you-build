# Before You Build

![Before You Build. Find what already solves the problem.](assets/banner.svg)

**A free, cross-agent skill that researches existing solutions before your coding agent starts implementing.**

[Quick start](#quick-start) · [Why use it](#why-use-it) · [Example](#example) · [Releases](https://github.com/MohammadMahdi-Abdolhosseini/before-you-build/releases) · [MIT License](LICENSE)

## Quick start

From the project where you want the skill, run:

```sh
npx skills add MohammadMahdi-Abdolhosseini/before-you-build --skill before-you-build
```

Select your agent when prompted. This works with Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, and other supported clients. Add `--global` to install it for your projects on this machine. [Skills CLI compatibility](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

Then ask your agent:

> Use Before You Build. I want to add resumable CSV imports to this project. Check existing options and wait for my decision.

<details>
<summary>Install as a Codex or Claude plugin</summary>

**Codex**

```sh
codex plugin marketplace add MohammadMahdi-Abdolhosseini/before-you-build
codex plugin add before-you-build@before-you-build
```

After adding the marketplace, you can also install **Before You Build** from the **Plugins** page in Codex. [Codex marketplace instructions](https://developers.openai.com/plugins/build/plugins#add-a-marketplace-from-the-cli)

**Claude Code**

```sh
claude plugin marketplace add MohammadMahdi-Abdolhosseini/before-you-build
claude plugin install before-you-build@before-you-build
```

Invoke it with `/before-you-build:before-you-build`. In Claude's web or desktop app, use **Plugins → Add → Add marketplace → Add from a repository** with the same GitHub address. [Claude marketplace instructions](https://support.claude.com/en/articles/13837440-use-plugins-in-claude#h_5b6328c194)

</details>

<details>
<summary>Install manually or use as a prompt</summary>

Download the standalone skill ZIP from [Releases](https://github.com/MohammadMahdi-Abdolhosseini/before-you-build/releases), or copy the [skill folder](skills/before-you-build/) into your agent's skills directory. Keep the folder name `before-you-build` and its contents together.

If your agent can't load skills, attach or paste [SKILL.md](skills/before-you-build/SKILL.md) and its [research guide](skills/before-you-build/references/research-guide.md), then ask the agent to follow them.

</details>

## Why use it

A new feature can start with the wrong assumption about what needs to be built. An editor feature, an existing dependency, or a small adapter may already solve the problem. A popular library may still miss a required platform, license, or workflow.

Before You Build gives you a pause to check those assumptions. Use it when choosing how to build a feature, evaluating a suggested dependency, or deciding whether a shared tool is worth maintaining.

| Step | What the agent does |
| --- | --- |
| **Research** | Identifies must-haves, checks existing code and built-in features, then searches GitHub and relevant registries or marketplaces, including the Unity Asset Store for Unity work. |
| **Compare** | Verifies fit, license, cost, compatibility, integration effort, and user feedback. Marks missing evidence or features explicitly. |
| **Decide** | Recommends a direction and waits for your choice before editing files, installing dependencies, or implementing anything. |

External verification requires web or repository search. Project-specific advice depends on the context the agent can read.

Agents with Python 3.11+ can use the [optional research helper](skills/before-you-build/references/research-guide.md#use-the-research-helper) to inspect manifests, collect GitHub candidates, and extract targeted evidence during the search. It returns compact JSON with source links so the agent can focus on comparing the options. The skill also works in agents that use their own web tools. [Replay benchmark](tests/fixtures/research/benchmark.md)

## Example

**Request**

> I want to create a multiplayer tool package for Unity that lets two developers test a scene and simulate a poor connection.

**Example decision brief**

| Option | Fit |
| --- | --- |
| Unity Multiplayer Play Mode and Multiplayer Tools | Covers the immediate editor workflow with multiple local players and a network simulator. |
| Runtime networking library | Relevant if the scope grows to online gameplay or session handling. |
| Custom editor package | Consider it if a repeated team workflow remains after trying the built-in tools. |

**Recommendation** Try the Unity packages first. If they cover the workflow, there’s no custom package to maintain. Wait for the user to choose before installing anything. [Unity multiplayer tooling](https://docs.unity.com/en-us/multiplayer)

## Make it a project default

Use your agent's project instructions file, such as `AGENTS.md` or `CLAUDE.md`, to request the checkpoint even when the prompt omits the skill name.

```text
Before implementing a new feature, system, or tool, use the installed Before You Build skill.
Research existing options, show the evidence, and wait for my decision before changing the project.
```

For a task where the approach is already decided, say “Skip the research checkpoint.”

## Contributing

See the [contribution guide](CONTRIBUTING.md) to report research misses or contribute changes. See the [changelog](CHANGELOG.md) for release details.
