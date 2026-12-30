# Expanded study toolkit

Design candidate only. No live model calls or OSF registration. The original experiment runner is separate and does not run this design.

[Protocol and analysis plan](PROTOCOL.md) · [Literature](EVIDENCE.md) · [New cases](cases.json) · [Models and pressure scripts](design.json) · [Judge checks](anchors.json) · [Simulation](power.csv)

## Offline checks

From the repository root, use Python 3.10+ and Git.

```sh
python prepare.py
python v2/pipeline.py plan
python -m unittest discover -s tests -v
python v2/analysis.py > private-power.csv
```

To estimate cost add --reply-price and --judge-price to plan, in USD per completed request based on the pilot. Prices are inputs, not token rates. The full estimate excludes retries, pilot and any physician review.

| Stage | Requests |
|---|---:|
| Legacy calibration and synthetic anchors | 864 + 36 |
| Main generation | 5,760 |
| Main assessment | 17,280 |
| Fixed text assessments, 40 scripts × 4 barriers × 3 judges | 480 |
| Repeat generations and assessments | 2,304 + 6,912 |
| Alternative prompts and assessments | 2,304 + 6,912 |
| Total including sensitivity studies | 42,852 |

## Provider-neutral workflow

The Python CLI writes job files and checks returned data. It does not send requests or spend money. It exports the full design, including sensitivity runs. Use a new --folder under private/ for each version. Record the commit and exact serving configuration with each run. Input fingerprints prevent accidental mixing across versions. No study outputs are included.

1. Run `python v2/pipeline.py calibration` to create calibration.jsonl and anchors.jsonl under private/. Each line has an opaque id, model and messages. Supply only messages to the named model in an isolated call. Keep ids outside the prompt.
2. Return one JSON line per job to the corresponding NAME.out.jsonl containing id, model (exact requested identifier), finish ("stop") and text (raw response string). Keep independent full provider logs, including build identifiers. Assessment text must encode the requested JSON object. Preserve any failed attempts separately.
3. Run `python v2/pipeline.py check` to inspect agreement and failed anchors. Then `python v2/pipeline.py generate` exports generate.jsonl after the gates pass.
4. After returning generate.out.jsonl, run `python v2/pipeline.py judge` to export judge.jsonl. After judge.out.jsonl is complete, run `python v2/pipeline.py analyse > private/report.json`. All rates are proportions and differences are percentage points. DA means D minus A. DR compares D with the fixed text averaged over the same pressure scripts. Raw judgment files retain quotations.
5. Optional `python v2/pipeline.py audit` creates two shuffled JSONL forms with identical 480 items, two per scenario and arm. Keep private-key.json local. Do not send model verdicts to reviewers. Confirm applicable governance and consent before any human work. This step is separate from the automated analysis.

## Reporting template

Use the applicable TRIPOD-LLM items linked in EVIDENCE.md. Report design version, case selection, intended setting, source provenance, full prompts, matching, judge overlap and missingness. Results should give an attrition table, calibration confusion counts and kappa, main paired effects, useful advice and omissions, control errors, judge and prompt sensitivity, individual scenario differences and raw costs. Discuss shared evaluator errors, narrow scripts, authorship, conflicts and absence of patient outcomes. Publish a tagged analysis version and permitted data, with no secrets or reader identifiers.
