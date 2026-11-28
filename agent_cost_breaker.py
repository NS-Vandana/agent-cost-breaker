import argparse, json, sys
from pathlib import Path

def analyze_trace(trace, policy):
    events = trace.get("events", [])
    max_usd = policy.get("max_session_usd", 2.0)
    max_tok = policy.get("max_tokens_per_turn", 45000)
    max_fail = policy.get("max_consecutive_tool_failures", 3)
    violations, score, tot_tok, tot_usd, consec = [], 100, 0, 0.0, 0
    for i, ev in enumerate(events, 1):
        tool, status = ev.get("tool", "tool"), ev.get("status", "ok")
        tok, usd = int(ev.get("tokens", 0)), float(ev.get("cost_usd", 0.0))
        tot_tok += tok; tot_usd += usd
        if tok > max_tok:
            violations.append(f"[CONTEXT_BLOAT] Turn {i} ({tool}) used {tok:,} tokens (limit: {max_tok:,})."); score -= 25
        consec = consec + 1 if status == "error" else 0
        if consec >= max_fail:
            violations.append(f"[RETRY_LOOP_TRIPPED] {consec} consecutive tool failures by turn {i}."); score -= 45; break
    if tot_usd > max_usd:
        violations.append(f"[BUDGET_EXCEEDED] Spend ${tot_usd:.2f} exceeded max_session_usd (${max_usd:.2f})."); score -= 35
    return max(0, score), violations, {"turns": len(events), "tokens": tot_tok, "usd": round(tot_usd, 4)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("trace")
    ap.add_argument("--policy", default="breaker_policy.json")
    ap.add_argument("--handoff-out", default="")
    args = ap.parse_args()
    policy = json.loads(Path(args.policy).read_text(encoding="utf-8-sig"))
    trace = json.loads(Path(args.trace).read_text(encoding="utf-8-sig"))
    score, v, t = analyze_trace(trace, policy)
    print(f"\n=== AGENT-COST-BREAKER: {args.trace} ===")
    print(f"Status: {'PASS' if not v else 'TRIPPED'} | Health Score: {score}/100 | Tokens: {t['tokens']:,} | Spend: ${t['usd']:.2f}")
    for item in v:
        print(f"  - {item}")
    if v and args.handoff_out:
        Path(args.handoff_out).write_text("# Circuit Breaker Handoff (PROGRESS_HANDOFF.md)\n" + "\n".join(f"- {x}" for x in v) + "\n", encoding="utf-8")
        print(f"  -> Handoff checkpoint written to {args.handoff_out}")
    return 1 if v else 0

if __name__ == "__main__":
    sys.exit(main())
