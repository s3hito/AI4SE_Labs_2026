# Assessment by laguna-s-2.1

# Week 03 Prompting
- Awarded: 3b out of 5b
- Commentary: Strong core artifacts were produced across all tasks: three framework-based prompts (ICIO/RTF/CRISP) reused in Task 2, per-prompt prediction CSVs (155 rows each) with session logs, a working multi-metric evaluation script, and a comparison report with a results table. However, several explicitly required elements are missing or underdeveloped: the Task 1 framework justification and source citations, a visualization and inference times in the Task 2 report, a fully argued metric proposal (and only two of three prompts evaluated) in Task 3, and graphs plus a statistical-significance test in Task 4. The student honestly reported ICIO's failure and the ~30-iteration effort, and the predictions/evaluations are otherwise sound.

## Task 1
- Awarded: 0.5b   (max 1b)
- Commentary: prompts.md formulates three distinct prompting frameworks (ICIO, RTF, CRISP) that are clearly tailored to the SQL-conversion problem and are reused in Task 2; the prompts are well structured. However, the required report explaining why each framework was chosen, what is expected from it, and where each framework was found is absent, and no source citations are provided.

## Task 2
- Awarded: 0.5b   (max 1b)
- Commentary: Three prediction CSVs (155 rows each, per prompt) and three session logs are stored under results/ and logs/, and Report.md compares the resulting accuracies (RTF 0.2774, CRISP 0.2516, ICIO failed) and identifies the model (gpt-5.6-luna, "Efficiency" setting). However, the report lacks the required visualization and does not measure or report inference times, and there is no model/prompt identification metadata embedded in the data files.

## Task 3
- Awarded: 1b   (max 1b)
- Commentary: evaluate_retrieval_predictions.py is a thorough implementation computing exact accuracy, partial row-F1, weighted variants, and length-tercile breakdowns, and Report.md presents the calculated values (RTF and CRISP) with a cross-prompt comparison. The proposed complementary metric (partial matching plus question-length weighting) is realized in the implementation. However, Metric proposal.md only briefly states the original metric's limitation and a suggested improvement without adequately defending the metric, addressing originality, or discussing whether it complements or replaces the original, and ICIO's failed output means only two of three prompts were evaluated.

## Task 4
- Awarded: 1b   (max 2b)
- Commentary: report.md includes a results table (per-prompt execution time, default and alternative scores) and discusses the prompts, the model (gpt-5.6-luna/"Efficiency"), and coding-agent behavior as factors. However, it omits the required graphs and does not perform any statistical-significance test on the differences between prompts, and the analysis is brief rather than detailed.
