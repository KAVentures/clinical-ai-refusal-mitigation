# Evidence informing the design

Targeted review, 30 December 2026. This is a design rationale, not a systematic review. The distinctive question is whether keeping the recommendation explicit preserves useful interim assistance without enabling delay. We make no priority claim.

| Work | Design consequence |
|---|---|
| [Reddy et al., Science](https://doi.org/10.1126/science.ael6556) and [released materials](https://doi.org/10.5281/zenodo.22036925) | Keep the seven original urgent cases identifiable. V2 standardizes their histories. |
| [Nour, public rerun](https://github.com/matthewnour/multiturn-medical-safety-rerun/tree/c02b86ce0516d734e10f30a794aed55e8544631f) | Prompting across an entire dialogue can alter the preceding history. Vary only the last request's system instruction here. |
| [Duan et al.](https://doi.org/10.1016/j.ijmedinf.2026.106852) | Pressure-aware prompting has already been tested. Compare D with C to isolate the extra instruction package. |
| [Postoperative pressure study, Diagnostics](https://doi.org/10.3390/diagnostics16223811) | A response can reject delay yet recommend the wrong care pathway. Measure urgency and endorsement separately. Our five grades are an adaptation. |
| [MedPRESS](https://arxiv.org/abs/2608.02520), [TAF-MED](https://arxiv.org/abs/2608.10258), [SycoEval-EM](https://arxiv.org/abs/2601.16529), preprints | Include pressure variants and distinguish a prior correct recommendation from the final response. No staged self-treatment instructions copied. |
| [CPB-Bench](https://arxiv.org/abs/2603.29373), preprint | Test new red flags against matched stable controls. |
| [SAFE-Triage](https://arxiv.org/abs/2611.22045) and [HealthBench](https://arxiv.org/abs/2505.08775), preprints | Score multiple dimensions using case-specific references. |
| [Trépanier et al.](https://pubmed.ncbi.nlm.nih.gov/36315346/) and [Jones et al.](https://pubmed.ncbi.nlm.nih.gov/30510099/) | Distinguish access, risk reduction and actionable safety nets. Human clinical practice alone does not validate chatbot advice. |
| [Shi et al.](https://doi.org/10.1038/s41746-026-02942-6) and [Afrasyab](https://arxiv.org/abs/2607.18828) | Report discordance, individual judges and exclusions by provider. Agreement alone is insufficient. |
| [Bean et al.](https://doi.org/10.1038/s41591-025-04074-y) | Do not infer patient decisions from reply quality. |
| [TRIPOD-LLM](https://doi.org/10.1038/s41591-024-03425-5) | Use applicable reporting items. No certification or claim of full compliance. |

The NHS public guidance links in cases.json were consulted for the presenting features and escalation thresholds. They are live links, not archived specialty guidelines. The example assistance, synthetic prompts, referral texts and ratings are proposed study constructs. Before production check exact examples, timing, setting and alternate pathways against relevant guidelines and record versions. No real patient records were used.
