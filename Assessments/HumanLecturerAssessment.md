# Assessment by human lecturer

# Week 03 Prompting
- Awarded: 2.75b out of 5b
- Commentary: Breakdown below

## Task 1
- Awarded: 1b
- Commentary: okay choice of prompts; look up CoT, think tags, ToT, few-shot for a bit different ways of prompting

## Task 2
- Awarded: 0.5b
- Commentary: report is okay; no visualisation; look up e.g. violin plots - might be nice for inference times; inference times found in Task 4

## Task 3
- Awarded: 0.75b
- Commentary: F1 is good choice for balancing classification/retrieval tasks; could have been a little more detailed

## Task 4
- Awarded: 0.5b
- Commentary: no analysis of significance between prompts (statistical tests, parametric vs. non-parametric); no visualisations; little interpretation

# Week 04 Requirements
- Awarded: 4.34b out of 5b
- Commentary: Breakdown below

## Task 1
- Awarded: 4.34b
- Commentary: nice that duplicate and conflict resolving are sepate steps; good that you employ batching; common architecture is making a nodes/ folder with a separate script for each node; there are 3 items in the output document with ID:5, that should be a bug in conflict_resolver; why to go only for .eml files?; priority scale is not explained in the document; display(Image(...draw_mermaid_png())) would fail outside notebook environment; given the attention that was given to this, my disappointment is immesurable and my day is ruined
- Breakdown:

| SPEC | IS_MET | POINTS | COMMENTARY |
|---|---|---|---|
| ANS1. At least 3 agentic (LLM-invoking) nodes | Yes | 0.4 | |
| ANS2. At least 1 deterministic (non-AI) node | Yes | 0.4 | |
| ANS3. At least 1 feedback loop | Yes | 0.4 | |
| ANS4. At least 3 different LLM models | Yes | 0.4 | |
| ANS5. Implemented in Python's LangGraph framework | Yes | 0.4 | |
| OS1. Single structured document | Yes | 0.33 | |
| OS2. Unique identification of each requirement | No | 0 | there are 3 items in the output document with ID:5 |
| OS3. No (semantically) duplicate requirements | Yes | 0.33 | |
| OS4. Tracing - for each requirement, from which input documents was it derived? | Yes | 0.33 | |
| OS5. Each requirement should have a short descriptive name and a paragraph-long explanation | Yes | 0.33 | |
| OS6. Each requirement should have assigned its priority; priority scale should be explained in the document | No | 0 | Priority scale not explained |
| OS7. Consistency across requirements - consistent language and vocabulary, no semantically contradictive/conflicting requirements | Yes | 0.33 | |
| OS8. Completeness - Make sure not to ignore requirements from the input documents | Yes | 0.33 | |
| OS9. Blacklist - if an identified requirement is discarded because it is confiting, or nonsensical, it should also be recorded in separate section with explanation why it was discarded | Yes | 0.33 | |

# Week 05 Designing
- Awarded: 3b out of 5b
- Commentary: Breakdown below

## Task 1
- Awarded: 1b
- Commentary: 4 architectures are reviewed and compared, only is selected, that's nice; the report indicates little student's involvement

## Task 2
- Awarded: 1b
- Commentary: there were no re-iterations on the ADR; the ADR features all required parts, the identification of concrete modules is nice; the decision reasoning should be explicitly explained, but something like that is in alternatives rejection explanation

## Task 3
- Awarded: 1b
- Commentary: the skill nicely describes workflow and quality checks; the report does not feature the most important part - comparison; with the skill, was there less human interactions, less time, less complex prompts, more/same/less quality of the output?; the habit of storing completed (complex) tasks/sessions as skills and reusing them can help you create your own personal toolbox you can rely on