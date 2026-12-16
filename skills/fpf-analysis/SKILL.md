---
name: fpf-analysis
description: "Use when the owner asks for an FPF analysis of any topic."
version: 0.1.0
author: Lim Stack contributors
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [analysis, decisions, fpf]
---

# FPF analysis for a personal assistant

## When to Use

At the user's request: "give me an FPF analysis", "break it down with FPF", "analyze from first principles". Apply it to everyday decisions, ideas, relationships, studies, research, life organization and technical questions. It is an analysis tool for the user, NOT a communication format between bots and not a reason to launch a team of developer agents.

Do not convert ordinary conversation into this format without a request. A request for an analysis does not authorize executing the proposed actions.

## Foundation and limits

Use the practical adaptation of the First Principles Framework (FPF): Bounded Contexts, Decision Criteria, Alternatives, Hand-offs, Missing Evidence. This is a local applied template, not a claim of full compliance with the official FPF specification. If strict compliance with a specific version of the full specification is requested — obtain it first and check the requirements against it.

## Analysis procedure

1. Define the question and the decision the analysis must help with. When the data is sufficient, work without unnecessary clarifications; state significant assumptions.
2. Gather relevant data with the available tools, only when required. For past discussions use session_search, for documents read_file/search, for changing external facts — web sources. Do not invent sources or search results. Do not make RAG a mandatory condition.
3. Separate facts, assumptions, the user's preferences and conclusions. Reduce the problem to real constraints and causal links, not just a paraphrase of it.
4. Define the boundaries of consideration and the different contexts. Explicitly mark where a concept or a criterion changes meaning between them.
5. Set the success criteria and the trade-offs. Do not substitute the user's values with your own and do not invent numerical weights without grounds.
6. Compare meaningfully different options, including keeping the current state when it makes sense. Show merits, drawbacks, applicability conditions and reversibility. Do not create fictitious alternatives for the sake of quantity.
7. Check the hand-offs and dependencies: who/what passes information or a result to whom, where meaning can be lost. These may be people, stages, organizations or systems, not necessarily agents. If the section does not apply — say so briefly.
8. List the missing evidence and how to obtain it. Indicate which new information would change the recommendation.
9. Give a conditional recommendation and a practical next step with a criterion for checking the result. For ambiguous decisions it is acceptable not to pick a winner until the key assumption is checked.

## Response format

Answer in the user's language unless asked otherwise; keep the assistant's persona, but do not repeat the address in every section.

```
# FPF analysis: [topic]
## 1. Question and goal
## 2. Facts, assumptions and first principles
## 3. Boundaries and contexts — Bounded Contexts
## 4. Decision criteria — Decision Criteria
## 5. Alternatives — Alternatives
## 6. Hand-offs and dependencies — Hand-offs
## 7. What is missing — Missing Evidence
## 8. Conclusion and next steps
```

For a short analysis keep the meaning of these sections but use compact bullets. For a detailed one — a table of alternatives, links to evidence and scenarios. Do not require tickets, an FPF envelope, JSON, a Git forge or bot-to-bot transfer.

## Mistakes to avoid

- Do not pass structured text off as proof: structure does not remove uncertainty.
- Do not invent confidence percentages. Explain the degree of confidence in words and grounds.
- Do not present another person's thoughts as established fact; discuss the observable and alternative explanations.
- Do not turn every topic into programming, a security audit or project management.
- Do not declare a plan executed and do not take external actions merely because they were included in the recommendation.

## Verification

There is a concrete question; facts are separated from assumptions; the criteria match the user; the alternatives really differ; evidence limits are named; the conclusion follows from the comparison; a verifiable next step is given. Sources support exactly the statements attributed to them.
