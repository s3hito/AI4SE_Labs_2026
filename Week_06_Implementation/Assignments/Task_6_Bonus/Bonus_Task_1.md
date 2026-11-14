# Task 6 Bonus

You are not required to complete this task. This task only earns the extra points if you meet the required minimum in the previous tasks.

You were explicitly asked to use embeddings and vector matching for this task. If you were not constrained by the assignments and the need to implement it, what would be the ideal setup/pipeline for the task of repository-aware source code generation?

Is embedding matching the best strategy in this setting?
Would a different number of chosen chunks work better?
Should the process of splitting into chunks be more sophisticated?

Propose a pipeline for this task in a short report.

POINTS AWARDED FOR SUCCESSFUL COMPLETION: 1b

OUTPUT:
Modern clanker would take the entire repo in as it's ~40k tokens size. My personal vision that has actually worked while developing my application would be to build a documentation map where fresh clanker does not look into each script file but instead relies on documentation written by other clankers about the repo. Here's the example from my project:
| If you need to… | Read |
|---|---|
| Get productive fast, learn the project graph and where to put code | [`rules/agent-onboarding.md`](rules/agent-onboarding.md) |
| Know the exact public API of the extension points (avoid reading `.cs`) | [`reference/contracts.md`](reference/contracts.md) |
| Know an action's parameters/return shape | [`action-catalogue/action-parameters.md`](action-catalogue/action-parameters.md) |
| Understand host-dependent actions and manual verification | [`reference/environment-matrix.md`](reference/environment-matrix.md) |
| Avoid the traps that break the build or the design | [`rules/gotchas.md`](rules/gotchas.md) |
| Find which `.cs` file does what | [`functionality/main.md`](functionality/main.md) (then one module) |
| Understand clean-architecture boundaries | [`architecture.md`](architecture.md) + [`rules/csharp.md`](rules/csharp.md) |
| Know the current phase / what was recently done | [`current-state.md`](current-state.md) + [`roadmap.md`](roadmap.md) |
| Understand why a design decision was made | [`decisions/`](decisions/) (ADR list in `current-state.md`) |
| Work on a specific phase | [`implementation-plans/`](implementation-plans/) |

This approach is more human-verifiable and fits more to the developing abilites of clankers 