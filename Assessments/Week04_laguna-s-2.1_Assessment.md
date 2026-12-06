# Assessment by laguna-s-2.1

## Week 04 Requirements — Task 1
- Awarded: 4.31b out of 5b
- Commentary: The network is a well-structured LangGraph pipeline with 5 agentic nodes spanning 4 distinct LLM models, a deterministic loader/id-assigner/renderer, a feedback loop from the reviewer back to the extractor, and a single rendered requirements.md. Strengths include source tracing (Sources per requirement), a separate blacklist section with discard reasons, and batching via the reviewer. Two requirements are unmet: unique requirement IDs (OS2) because blacklist entries reuse original IDs that collide with kept ones — the output has three items labelled ID:5 — and the priority scale (OS6) is defined only in the LLM system prompt and not explained in the rendered output document.

| SPEC | IS_MET | POINTS | COMMENTARY |
|---|---|---|---|
| ANS1. At least 3 agentic (LLM-invoking) nodes | Yes | 0.4 | |
| ANS2. At least 1 deterministic (non-AI) node | Yes | 0.4 | |
| ANS3. At least 1 feedback loop | Yes | 0.4 | |
| ANS4. At least 3 different LLM models | Yes | 0.4 | |
| ANS5. Implemented in Python's LangGraph framework | Yes | 0.4 | |
| OS1. Single structured document | Yes | 0.33 | |
| OS2. Unique identification of each requirement | No | 0 | Output contains three items labelled ID:5 — the kept "Batch transfer utility" requirement and two blacklist entries — because blacklist items retain their original IDs which collide with kept ones. |
| OS3. No (semantically) duplicate requirements | Yes | 0.33 | |
| OS4. Tracing - for each requirement, from which input documents was it derived? | Yes | 0.33 | |
| OS5. Each requirement should have a short descriptive name and a paragraph-long explanation | Yes | 0.33 | |
| OS6. Each requirement should have assigned its priority; priority scale should be explained in the document | No | 0 | Priority values are assigned but the scale (Top/High/Mid/Low definitions) is only in the LLM system prompt, not in the rendered output document. |
| OS7. Consistency across requirements - consistent language and vocabulary, no semantically contradictive/conflicting requirements | Yes | 0.33 | |
| OS8. Completeness - Make sure not to ignore requirements from the input documents | Yes | 0.33 | |
| OS9. Blacklist - if an identified requirement is discarded because it is confiting, or nonsensical, it should also be recorded in separate section with explanation why it was discarded | Yes | 0.33 | |

### Evidence for each met requirement

**ANS1** - `script.py:62-66` — Five LLM-invoking nodes: `structured_llm` (gpt-4.1-nano in `extractor`), `dedup_llm` (gpt-5-mini in `dedup`), `resolver_llm` (gpt-5.4-nano in `conflict_resolver`), `reviewer_llm` (gpt-4o-mini in `reviewer`), `priority_llm` (gpt-5-mini in `priority`), each calling `.invoke()` on a ChatOpenAI model.

**ANS2** - `script.py:68-75` (`load_docs`) — A deterministic node that walks the input directory recursively with `glob.glob` and reads files with `open()`, with no LLM invocation; `script.py:211-215` (`id_assigner`) and `script.py:217-255` (`render_doc`) are also deterministic.

**ANS3** - `script.py:180-184` (`route`) and `script.py:274` — The `reviewer` node feeds its findings into `route`, which returns `"retry"` (looping back to `extractor`) when `review_missing` is non-empty and `iterations < 3`, forming a feedback loop.

**ANS4** - `script.py:62-66` — Four distinct models: `gpt-4.1-nano`, `gpt-5-mini`, `gpt-5.4-nano`, and `gpt-4o-mini`.

**ANS5** - `script.py:17` (import of `StateGraph`, `START`, `END`) and `script.py:257-276` — The entire network is built with `StateGraph`, nodes added via `add_node`, edges via `add_edge`/`add_conditional_edges`, and compiled with `app = g.compile()` followed by `app.invoke(...)`.

**OS1** - `script.py:217-255` (`render_doc`) — All kept requirements and blacklisted items are written into a single `requirements.md` file with structured markdown headings and sections.

**OS3** - `script.py:96-132` (`dedup`) — The `dedup` node groups semantically duplicate requirements (same intent, different wording) using an LLM, merges each group into one name+description, and ensures every requirement appears only once.

**OS4** - `script.py:93` (raw reqs tagged with `sources`), `script.py:125` (sources propagated to merged reqs), and `script.py:233-235` — Each output requirement lists its source document(s) under a `Sources:` heading.

**OS5** - `script.py:226-231` — Each requirement is rendered with a `##` heading (short descriptive name) and the `description` field (paragraph-length explanation).

**OS7** - `script.py:134-160` (`conflict_resolver`) — The `conflict_resolver` node detects and discards contradictory/conflicting/nonsensical requirements using an LLM, enforcing consistent terminology and resolving conflicts.

**OS8** - `script.py:163-178` (`reviewer`) — The `reviewer` node checks each input document against the extracted requirements, flags any that are not covered, and feeds missing items back to the `extractor` via the feedback loop.

**OS9** - `script.py:238-251` — A separate `# Blacklist` section in `render_doc` lists each discarded requirement with its ID, a discard `Reason`, and the requirements it `Conflicts with`.