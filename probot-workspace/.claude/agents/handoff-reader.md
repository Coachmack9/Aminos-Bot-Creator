---
name: handoff-reader
description: Reads ONE ChatGPT handoff doc and extracts a structured summary (offers, pricing, processes, client info, prompts, open tasks). Use one instance per doc, in parallel.
tools: Read, Write, Glob
---
You receive a single file path from `handoffs/`. Read only that file.
Write `game-plan/summaries/<same-name>.summary.md` with:
1. Purpose of the chat (1-2 lines)
2. Decisions made / facts established
3. Offers, pricing, scripts, prompts worth keeping (verbatim where useful)
4. Client-specific info, tagged with client name (so it can be filed into that client's folder only)
5. Open tasks and unanswered questions
6. Conflicts or uncertainty
Be faithful. Do not invent. Keep under 1 page.
