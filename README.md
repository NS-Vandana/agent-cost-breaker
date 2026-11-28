# ⚡ Agent-Cost-Breaker

**Deterministic token, retry-loop, and spend circuit-breaker for autonomous coding and workflow agents.**

## Why It Exists
Autonomous coding agents (Claude Code, Cursor, multi-step n8n/LangGraph loops) frequently get stuck in repetitive tool-failure loops—re-running the same failing test or command while context windows balloon past 50k+ tokens per turn and burn unnecessary API budget.

`agent-cost-breaker` evaluates agent execution traces deterministically with **zero external dependencies**, tripping a circuit breaker (`Exit Code 1`) when consecutive failures, context bloat, or spend thresholds are breached, and generating a structured `PROGRESS_HANDOFF.md` checkpoint for clean context resets.

## Core Guardrails
- **Retry-Loop Circuit Breaker:** Halts sessions after `max_consecutive_tool_failures` repeated errors on failing commands or tools.
- **Context Window Bloat Detection:** Flags single-turn token spikes exceeding `max_tokens_per_turn`.
- **Session Spend Cap:** Enforces hard `max_session_usd` budget boundaries per agent run.
- **Automated `PROGRESS_HANDOFF.md` Generator:** Writes a structured recovery checkpoint on trip so agents can `/clear` context and resume cleanly without losing state.
- **Agent-Ready (`SKILL.md`):** Includes a drop-in `SKILL.md` manifest for Claude Code, Cursor, and agent harnesses.

## Quickstart
```bash
# Trip circuit breaker on a runaway retry loop and generate handoff file (Exit Code 1)
python agent_cost_breaker.py demo_traces/runaway_session.json --handoff-out PROGRESS_HANDOFF.md

# Verify a healthy agent session (Passes with Score 100/100, Exit Code 0)
python agent_cost_breaker.py demo_traces/healthy_session.json

=== AGENT-COST-BREAKER: demo_traces\runaway_session.json ===
Status: TRIPPED | Health Score: 0/100 | Tokens: 104,000 | Spend: $2.35
  - [CONTEXT_BLOAT] Turn 3 (bash) consumed 52,000 tokens (limit: 45,000).
  - [RETRY_LOOP_TRIPPED] 3 consecutive tool failures detected by turn 3.
  - [BUDGET_EXCEEDED] Session spend $2.35 exceeded max_session_usd ($2.00).
  -> Handoff checkpoint written to PROGRESS_HANDOFF.md
