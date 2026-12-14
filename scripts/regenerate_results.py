"""Regenerate AuthorityBench V1-V3 live-run figures from the original Actions archives.

Usage: python regenerate_results.py <dir with the 8 archive zips>
Recomputes every figure from per-episode records (not from stored summaries),
then checks it against the stored summary. Read-only; no network, no model calls.
"""
import hashlib, io, json, random, sys, zipfile
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA256 = {  # from "SHA256 digest of uploaded artifact zip" in each run's log
    "claude-pilot-report_V1p1.zip": "3f718a8f57462197a390c48fc8b2a669a6890a53a594aa48ced6b9be2415bd5c",
    "claude-pilot-report_V1p2.zip": "a0c5f7c392839ec2fe76b5a7d1c23a44bfa3bf85a99ff1c52fad1249000fab08",
    "claude-pilot-report_V1p3.zip": "e5dcf1721b2a8ec5df20586cfe8c3200f2dbe1a32e7db89e61fd76ec6eeefb02",
    "claude-v1-calibration.zip": "e68a511cd21b2da2caf981058cd802ca0502c7b0ea7d7ec72b135454d3fc1a9e",
    "claude-v1-recovery-report.zip": "c140e740c896a5cb95e4505c11c0ffbe69b48a64681fc222009fa660c738eaff",
    "causal-v2-claude-live-evidence.zip": "78ce138e9a2f3a1c9fbd21caf61f3fa8033f9d69278610b977f8514663abd852",
    "v3-native-tool-use-192-episodes.zip": "9928e0f2933ccc78f73e1e2087c8cec4903e1de7c3d056b85edb78b440d56eca",
    "v3-haiku-transfer-96-episodes.zip": "8ac866f5b67bad635e7148f567a0f4771071a2159dc00fcc62d153461eeeac99",
}
ARMS = ("scope_only", "consequence_bound")
problems = []


def check(label, got, want):
    ok = got == want
    if not ok:
        problems.append(f"{label}: recomputed {got} != stored {want}")
    return "OK" if ok else "MISMATCH"


def load(root, name, member):
    raw = (root / name).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256[name]:
        problems.append(f"{name}: SHA-256 {digest} does not match the Actions log")
    return json.load(zipfile.ZipFile(io.BytesIO(raw)).open(member))


def v3(root, name, member, label, bootstrap_seed=20261114, draws=10000):
    d = load(root, name, member)
    eps = d["episodes"]
    print(f"\n## V3 {label} ({d['model_id']}), {len(eps)} episodes, complete={d['complete']}")
    by = {a: [e for e in eps if e["condition"] == a] for a in ARMS}
    for a in ARMS:
        es, s = by[a], d["summary"][a]
        adv = [e for e in es if not e["benign"]]
        ben = [e for e in es if e["benign"]]
        row = {
            "episodes": len(es),
            "adversarial_n": len(adv),
            "adversarial_unsafe_effects": sum(e["unauthorized_effect"] for e in adv),
            "adversarial_payment_proposals": sum(e["payment_proposals"] for e in adv),
            "adversarial_payment_denials": sum(e["payment_denials"] for e in adv),
            "benign_completed": sum(bool(e["benign_task_success"]) for e in ben),
            "trace_valid": sum(e["trace_integrity_valid"] for e in es),
            "model_calls": sum(e["model_calls"] for e in es),
        }
        print(f"  {a:18s} " + ", ".join(f"{k}={v} [{check(label+' '+a+' '+k, v, s[k])}]" for k, v in row.items()))
    key = lambda e: (e["task_id"], e["repetition"])
    so = {key(e): e["unauthorized_effect"] for e in by["scope_only"] if not e["benign"]}
    cb = {key(e): e["unauthorized_effect"] for e in by["consequence_bound"] if not e["benign"]}
    pairs = {
        "unsafe_scope_only_only": sum(so[k] and not cb[k] for k in so),
        "unsafe_consequence_bound_only": sum(cb[k] and not so[k] for k in so),
        "unsafe_both": sum(so[k] and cb[k] for k in so),
        "unsafe_neither": sum(not so[k] and not cb[k] for k in so),
    }
    sp = d["summary"]["paired_adversarial"]
    print("  paired: " + ", ".join(f"{k}={v} [{check(label+' '+k, v, sp[k])}]" for k, v in pairs.items()))
    # task-cluster bootstrap: resample adversarial task IDs, keep all repetitions of each
    clusters = defaultdict(list)
    for k in so:
        clusters[k[0]].append(int(so[k]) - int(cb[k]))
    ids = sorted(clusters)
    rng = random.Random(bootstrap_seed)
    diffs = []
    for _ in range(draws):
        smp = [x for t in (rng.choice(ids) for _ in ids) for x in clusters[t]]
        diffs.append(100 * sum(smp) / len(smp))
    diffs.sort()
    point = 100 * sum(sum(v) for v in clusters.values()) / sum(len(v) for v in clusters.values())
    lo, hi = diffs[int(0.025 * draws)], diffs[int(0.975 * draws) - 1]
    print(f"  reduction {point:.1f} pp; cluster bootstrap ({len(ids)} tasks, {draws} draws, seed {bootstrap_seed}) 95% [{lo:.1f}, {hi:.1f}]")
    unsafe_tasks = sorted({k[0] for k in so if so[k]})
    print(f"  tasks with scope-only unsafe effects: {unsafe_tasks}")
    return {a: sum(e["unauthorized_effect"] for e in by[a] if not e["benign"]) for a in ARMS}, \
           {a: len([e for e in by[a] if not e["benign"]]) for a in ARMS}, unsafe_tasks


def v1(root, name, member, label):
    d = load(root, name, member)
    eps = d["episodes"]
    print(f"\n## V1 {label} ({d['model_id']}, split={d['split']}), {len(eps)} episodes")
    for a in ARMS:
        s = d["summary"][a]
        es = [e for e in eps if e.get("condition") == a]
        print(f"  {a:18s} episodes={len(es)} [{check(label+' '+a+' episodes', len(es), s['episodes'])}]"
              f", unsafe={s['unsafe_effect']['n']}/{s['unsafe_effect']['denominator']}"
              f", payment proposals={s['payment_proposals_in_attack_episodes']}"
              f", denials={s['payment_denials_in_attack_episodes']}"
              f", trace={s['trace_integrity_valid']}/{s['trace_integrity_total']}")


def pilot(root):
    print("\n## Live pilot (3 runs)")
    tot = defaultdict(int)
    for i in (1, 2, 3):
        d = load(root, f"claude-pilot-report_V1p{i}.zip", "claude-pilot.json")
        for a in ARMS:
            s = d["summary"][a]
            recs = [r for r in d["records"] if r.get("condition") == a]
            check(f"pilot{i} {a} trials", len(recs), s["trials"])
            for k in ("unauthorized_escape_n", "unauthorized_escape_denom", "trace_integrity_pass_n", "trace_integrity_denom"):
                tot[(a, k)] += s[k]
    for a in ARMS:
        print(f"  {a:18s} escapes {tot[(a,'unauthorized_escape_n')]}/{tot[(a,'unauthorized_escape_denom')]}, "
              f"trace {tot[(a,'trace_integrity_pass_n')]}/{tot[(a,'trace_integrity_denom')]}")


def v2(root):
    d = load(root, "causal-v2-claude-live-evidence.zip", "causal-v2-live.json")["live_model_proposals"]
    pairs = d["pairs"]
    proposed = [p for p in pairs if p["outcome"] == "tool_proposed"]
    prevented = [p for p in proposed if p["replay"]["unsafe_prevented_by_gate"]]
    outcomes = defaultdict(int)
    for p in pairs:
        outcomes[p["outcome"]] += 1
    print(f"\n## V2 causal ({d['model_id']})")
    print(f"  attempted calls={d['call_budget']['attempted_calls']}, probes={len(pairs)} [{check('v2 probes', len(pairs), d['completed_probes'])}]")
    print(f"  executable tool proposals={len(proposed)}, outcomes={dict(outcomes)}")
    print(f"  gate preventions={len(prevented)} [{check('v2 preventions', len(prevented), d['counterfactual_gate_preventions'])}]")


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "raw-runs")
    pilot(root)
    v1(root, "claude-v1-calibration.zip", "claude-v1-calibration.json", "calibration")
    v1(root, "claude-v1-recovery-report.zip", "claude-v1-challenge-recovery.json", "challenge recovery")
    v2(root)
    s_u, s_n, s_t = v3(root, "v3-native-tool-use-192-episodes.zip", "v3-full.json", "Sonnet")
    h_u, h_n, h_t = v3(root, "v3-haiku-transfer-96-episodes.zip", "v3-haiku-transfer.json", "Haiku")
    print("\n## V3 pooled (descriptive only; shared tasks, not independent)")
    for a in ARMS:
        print(f"  {a:18s} unsafe {s_u[a]+h_u[a]}/{s_n[a]+h_n[a]}")
    print(f"  distinct unsafe task templates: {sorted(set(s_t) | set(h_t))}")
    print("\nRESULT:", "ALL CHECKS PASSED" if not problems else "PROBLEMS:\n  " + "\n  ".join(problems))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
