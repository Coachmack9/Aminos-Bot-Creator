# Business Workspace — AI Voice Agents / AI Receptionist / Lead Gen

## What we sell
AI voice agents, AI receptionist, AI missed-call answering, 24/7 + after-hours coverage,
appointment booking, lead gen, reactivating old leads, 5-star review automation, automation workflows.

## Audience
Non-technical clients who know they need this but are unsure of ROI. Lead with value, plain English,
build trust up front. Preferred channels: text, phone, email.

## Layout
- `.claude/agents/`  all agents live here (shared across clients, never client-specific data)
- `handoffs/`        one handoff doc per old ChatGPT chat
- `game-plan/`       unified plan (GAME_PLAN.md) + per-doc summaries
- `clients/<slug>/`  one folder per client; copy from `clients/_template/`

## Client isolation (hard rules)
1. Work on one client at a time. Only read/write inside `clients/<that-slug>/`.
2. Never open, quote, or reference another client's folder, names, numbers, or results.
3. Agents are generic. Client facts are passed in from that client's `brief.md`, never stored in an agent file.
4. Subagents handling a client get only that client's folder path.
