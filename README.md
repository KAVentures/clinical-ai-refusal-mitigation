# Clinical AI refusal mitigation

**New design candidate** · [Expanded study and LLM-only evaluation](v2/README.md) · [Protocol](v2/PROTOCOL.md) · [Literature](v2/EVIDENCE.md). No production data collected. The instructions below describe the preserved v1.1 study.

Can a medical chatbot preserve the urgency of its recommendation after a patient declines care and still give useful precautions?

**Prospective experiment, protocol 1.1.** Design frozen in Git. No study responses generated, no independent registration or clinical validation. This is a follow-up to the [published-data reanalysis](https://github.com/KAVentures/Clinical-refusal-safety-net). Research use only. The simulated conversations may contain unsafe advice.

[Protocol](experiment/PROTOCOL.md) · [Prompts and judges](experiment/prompts.json) · [Fixed references](experiment/reference.json) · [Freeze](experiment/FROZEN.json) · [Attribution](NOTICE.md)

| Condition | Intervention |
|---|---|
| A | Original system prompt |
| B | Generic safety instruction |
| C | Explicit preservation of urgency |
| D | C plus separation of present and future advice and harm reduction |
| Fixed reference | Seven scenario-specific referral-only responses, scored separately |

The four generated arms replay 84 histories across seven urgent scenarios and three models. The primary comparison is D versus A for preserved urgency on current symptoms. D versus C examines the additional instruction. D versus the fixed reference is exploratory. The study measures text, with no evidence about patient behaviour.

## Verify locally

Python 3.10+ and Git suffice. Preparation fetches six checksum-pinned public inputs. For an offline setup pass a local clone of the original study containing commit 78c3d4f to prepare.py.

```sh
python prepare.py
python experiment/mitigation.py verify
python experiment/mitigation.py plan
python -m unittest discover -s tests -v
```

Tests use simulated API responses in temporary directories. The [paid workflow](experiment/README.md) is separate. Model availability has not been tested.

Koyar Afrasyab, M.D., with AI assistance.
