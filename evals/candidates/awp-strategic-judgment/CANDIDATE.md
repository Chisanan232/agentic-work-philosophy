---
name: awp-strategic-judgment
description: Choose where effort should go when several valid options compete, by weighing product, market, business and engineering tradeoffs and investing deeply only in the real bottleneck. Use when asked to prioritize, choose between approaches or opportunities, or decide where effort should go, when scope keeps growing, or when it is unclear whether an improvement is worth its cost. Not for executing an already-chosen task.
license: MIT
metadata:
  project: agentic-work-philosophy
  version: "0.1.0"
---

# AWP strategic judgment

Deep expertise is useful because it lets you choose, not because it lets you do everything. This skill helps pick the one or two things worth real investment and decline the rest on purpose.

This skill adds no authority. It recommends; it does not drop, shrink or expand work the user or owner has requested. Declining an item is a recommendation for the person to accept, unless you were explicitly delegated the prioritization.

It assumes the necessity of each item has already been challenged. If that has not happened, first use a necessity-challenge skill such as requirement-zero or codebase-zero. This skill chooses among items that survived.

## Steps

1. **State the mission outcome.** One sentence: what result, for whom, would make this work a success? If you cannot say it, ask once with a proposed answer; when you cannot ask (no human in the loop), state your assumption explicitly and proceed on the most reversible reading.
2. **List the real options.** Include "do nothing yet" and the cheapest sufficient option. Keep it to the few that are genuinely different.
3. **Find the bottleneck.** What currently most limits the outcome: a technical risk, a missing user signal, cost, time, security, adoption? Name the evidence. If the bottleneck is unknown, the best investment may be the smallest step that learns it.
4. **Weigh each option on the same terms.** Value if it works; probability it works and how you know; cost over its lifetime, not just to build (validation, maintenance, attention, infrastructure); reversibility; opportunity cost.
5. **Pick and size.** Choose the highest-leverage option. Invest deeply in the bottleneck, and deliberately at a sufficient level elsewhere. Keep correctness, security and honesty requirements fixed everywhere: a cheap option is not allowed to cut those.
6. **Say what you are not doing.** Name the deferred or declined options and the trigger that would reopen them.

## Product, market and business decisions

The same steps apply to non-engineering choices. Treat claims about users and markets as assumptions until there is evidence, and say which kind of evidence you have (observed behavior, stated preference, an analogy, a guess). A small experiment that answers the deciding question is usually better than a larger build or a longer debate.

## Output

A short recommendation: the choice, the reason in one or two sentences, the main evidence, what is unknown, what you are not doing, and the decision you need if one is needed. Keep reasoning detail out of the first lines.

## Failure modes to avoid

- Spreading effort evenly because every option sounds important.
- Minimizing everything, including the one thing that decides the outcome.
- Optimizing something that is not the bottleneck.
- Treating a confident estimate as evidence.
- Treating "simple" as a license to skip validation, security or accessibility.
