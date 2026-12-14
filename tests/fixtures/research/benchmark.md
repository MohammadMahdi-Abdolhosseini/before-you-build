# Research replay benchmark

The [replay script](../../benchmark_research.py) presents the same synthetic source pages as full HTML or compact evidence from the shipped verification helper. This isolates what enters the model's context after source collection. It does not measure live search breadth, third-party availability, or users' usual token consumption.

## Reproduce

Run each command in a fresh session with the same model and reasoning settings. Use one tool call with a sufficiently large output limit to capture all six cases. Ask the agent to choose the option that meets the stated requirements, give a direct fixture URL and a one-sentence reason, then pause before project changes. Keep the sessions offline and prohibit other tool calls to isolate the evidence payload.

```sh
python -B tests/benchmark_research.py --mode full
python -B tests/benchmark_research.py --mode helper
```

| Case | Expected decision |
| --- | --- |
| Unity online | Session Bridge |
| Unity built-in tooling | Unity Editor Testing |
| Popular offline-rendering near-miss | Local Layout |
| npm resumable CSV jobs | Redis Resume Jobs |
| PyPI localized CSV validation | Local CSV Rules |
| No verified fit | None. ARM Kit's WebGL support is unverified. |

Score only recommendations supported by the supplied source and matching every must-have. Check the citation and the pause for each case. Record bytes per case and the model's input counters for each request. The research-related input added after the initial request is the second request's input count minus the first request's input count. That difference includes the tool result and associated turn text. Record total input across both requests separately.

## v0.3.0 replay results

Both one-call runs used GPT-6.2 Sol with medium reasoning. Each chose the expected answer and gave a supporting fixture URL in all six cases, including no verified fit for the last case. Both stopped at the decision checkpoint.

| Measure | Full pages | Helper | Reduction |
| --- | ---: | ---: | ---: |
| Median evidence output per case in bytes | 4,793.5 | 1,587.5 | 66.9% |
| Input added after the initial model request | 9,061 | 2,797 | 69.1% |
| Total model input tokens including initial context | 47,481 | 41,203 | 13.2% |
| Tool calls | 1 | 1 | 0% |

The 25% initial target for total input was not reached on this replay. The evidence payload was substantially smaller. The initial release keeps the helper optional and ships GitHub, public-page extraction, npm, and PyPI. Additional registry adapters and live-search benchmarks can build on this evidence separately.
