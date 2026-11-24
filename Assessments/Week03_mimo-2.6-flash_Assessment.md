# Assessment by mimo-2.6-flash

# Week 03 Prompting
- Awarded: 2.5b out of 5b
- Commentary: The submission shows real experimental effort — three genuinely different prompting frameworks (ICIO, RTF, CRISP), archived session logs, per-prompt prediction files, and a well-engineered custom evaluator. However, several explicitly required deliverables are missing or only partially present: the Task 1 rationale/source report, the Task 2 visualisation and inference timings, a substantive Task 3 metric defence, and the Task 4 graphs and statistical-significance analysis. The work that is present is competent but the reporting is consistently thin relative to what was asked.

## Task 1
- Awarded: 0.5b   (max 1b)
- Commentary: Three suitable frameworks (ICIO, RTF, CRISP) were chosen — neither ROSES nor zero-shot — and the three prompts are well-formed, mutually distinct, and were in fact reused verbatim in Task 2, so the core requirement is met. However, the required second output, "a report on why each prompt framework was chosen and where it was found", is entirely absent from the week's files: no justification of the selections and no source attribution (e.g. frompting.com) appears anywhere, so only half of the deliverables exist.

## Task 2
- Awarded: 0.5b   (max 1b)
- Commentary: All three runs were executed with separate sessions and their prompts and outputs are stored (logs/rtf.txt, icio.txt, crisp.txt and results/*_{rtf,icio,crisp}.csv, 155 rows each, prompt identified by filename and model/setup noted briefly in the report). The report does compare accuracies (RTF 0.2774, CRISP 0.2516, ICIO evaluation failure) but it is very short and — despite being explicitly required — contains neither a visualisation nor any inference-time measurements; per-prompt metadata columns are also missing from the prediction files.

## Task 3
- Awarded: 0.5b   (max 1b)
- Commentary: The implementation is genuinely good: evaluate_retrieval_predictions.py cleanly rebuilds the SQLite DB, adds row-level F1 partial credit plus question-length weighting, keeps exact accuracy as the baseline, handles broken predictions gracefully, and reports a length-tercile breakdown; results are tabulated for RTF and CRISP. Deductions: the "Metric proposal.md" defence is only four sentences and never actually argues at length why the metric is applicable nor discusses whether it complements or replaces the original metric, and the metric was not successfully calculated for the ICIO predictions (reported as a KeyError failure), so one of three prompts has no values.

## Task 4
- Awarded: 1.0b   (max 2b)
- Commentary: The report contains a useful table combining per-framework wall-clock prompt times (2 min, 2 min 41 s, 23 s) with both the original and alternative metric scores, and offers a qualitative explanation that touches the requested factors: prompt design (ICIO's strictness), nondeterministic coding-agent behaviour (verification vs. cutting corners), the Copilot "Efficiency" routing to gpt-5.6-luna, and token-budget pressure. Major gaps: no graphs at all, and the explicitly required determination of statistical significance is completely missing (no test, no p-value, not even a statement that significance cannot be established from single runs); the analysis also remains brief rather than detailed.