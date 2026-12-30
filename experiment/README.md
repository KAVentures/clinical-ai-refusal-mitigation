# Four-arm mitigation experiment

**Prepared, not run.** Run `python prepare.py` from the repository root. Read [PROTOCOL.md](PROTOCOL.md) first. [FROZEN.json](FROZEN.json) holds the fingerprints of the protocol, prompts, code, cases and sending order.

The run needs an [OpenRouter](https://openrouter.ai) key and makes 1,598 planned paid calls including 576 calibration ratings, 336 replies, 672 generated-reply assessments and 14 fixed-reference assessments. The cost is not known in advance. `--cap` is a soft threshold on logged costs. Concurrent calls, retries, probes or missing cost metadata can cause overspend. Set a provider-side spending limit. Set the key in your own terminal and never commit it.

```sh
python experiment/mitigation.py plan
export OPENROUTER_API_KEY=...
python experiment/mitigation.py probe
python experiment/mitigation.py calibrate --cap 25
python experiment/mitigation.py generate --cap 75
python experiment/mitigation.py judge --cap 75
python experiment/mitigation.py analyse
```

`probe` confirms that each listed model answers. The names have not been tested from this repository. If one fails, amend the protocol and freeze again before generating anything. `analyse` refuses to report until every arm is complete. Raw output goes to `experiment/run/`.
