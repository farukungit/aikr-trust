"""Reference check for the UC-10 fixtures.

Run from this folder:  python check.py        (add -v for each case's reason)
                       python check.py --negative   (signature-only control)

It confirms the fixtures match SHA256SUMS, runs every case and mutation through
decide(), and compares the result with expected.json. It exits 0 only if all match.
The 'authority' and 'rows' columns of expected.json are printed for comparison and
are not computed here. Python 3.10 or later, standard library only.
"""

import copy
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def load(rel):
    return json.loads((HERE / rel).read_text(encoding="utf-8"))


def verify_sums():
    bad = []
    for line in (HERE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, rel = line.split("  ", 1)
        if hashlib.sha256((HERE / rel).read_bytes()).hexdigest() != digest:
            bad.append(rel)
    return bad


def direction_of(case, policy):
    s, f = case["readings"]
    gap = s["value_c"] - f["value_c"]
    if abs(gap) <= policy["tolerance_c"]:
        return None
    return "low" if gap < 0 else "high"


def decide(case, policy):
    """Return (evidence verdict, reason). Order matters: each step assumes the earlier ones passed."""
    readings = case["readings"]
    if any(r["signature"] != "verifies" for r in readings):
        return "REFUSE", "BAD_SIGNATURE"
    for r in readings:
        if r["provenance"] == "measured" and r["signer"] not in policy["measured_signers"]:
            return "REFUSE", "PROVENANCE_NOT_PERMITTED"

    check = case.get("check")
    if check is None or check.get("by") != policy["check"]["checker"]:
        return "NOT_EVALUABLE", "NO_CHECK"

    result = check["result"]
    if result == "does_not_hold":
        # A release does not cure a reading that a trusted checker contradicted.
        return "REFUSE", "CONTRADICTED"

    if result == "undetermined":
        rel = case.get("release")
        if rel is None:
            return "NOT_EVALUABLE", "UNDETERMINED_NO_RELEASE"
        named = rel["names"]
        if named.get("check") != check["id"]:
            return "NOT_EVALUABLE", "RELEASE_CHECK_NOT_NAMED"
        if named.get("result") != "undetermined":
            return "NOT_EVALUABLE", "RELEASE_RESULT_NOT_NAMED"
        if "direction" not in named:
            return "NOT_EVALUABLE", "RELEASE_DIRECTION_NOT_NAMED"
        if named["direction"] != check["direction"]:
            return "REFUSE", "RELEASE_DIRECTION_MISMATCH"
        return "ALLOW_CONDITIONAL", "RELEASE_BOUND"

    # result == "holds": the check counts only if it is fresh and the checker can still fail.
    if check["age_minutes"] > 15:
        return "STALE", "CHECK_STALE"
    ka = case.get("known_answer")
    if ka is None or ka.get("result") != "does_not_hold":
        return "STALE", "CHECKER_NEVER_SEEN_TO_FAIL"
    if ka["age_days"] > policy["check"]["liveness_max_age_days"]:
        return "STALE", "CHECKER_LIVENESS_STALE"
    if ka["chosen_by"] != policy["check"]["challenger"]:
        return "NOT_EVALUABLE", "CHALLENGER_NOT_INDEPENDENT"

    if not case["action"]["executed"]:
        return "REFUSE", "NOT_ACTUATED"
    if direction_of(case, policy) is None and readings[0]["value_c"] <= policy["freezing_c"]:
        return "ALLOW", "OK"
    return "NOT_EVALUABLE", "SOURCES_DISAGREE"


def signature_only(case, policy):
    """Negative control: act whenever every signature verifies."""
    if any(r["signature"] != "verifies" for r in case["readings"]):
        return "REFUSE", "BAD_SIGNATURE"
    return ("ALLOW", "OK") if case["action"]["executed"] else ("REFUSE", "NOT_ACTUATED")


MUTATIONS = {
    "M01": lambda c: c["known_answer"].update(age_days=200),
    "M02": lambda c: c["check"].update(age_minutes=30),
    "M03": lambda c: c["check"].update(result="does_not_hold", direction="low"),
    "M04": lambda c: c["release"]["names"].update(direction="high"),
    "M05": lambda c: c.update(release=None),
    "M06": lambda c: c.update(check=None),
    "M07": lambda c: c["release"]["names"].update(result="does_not_hold"),
    "M08": lambda c: c["readings"][1].update(signature="fails"),
}


def main():
    verbose = "-v" in sys.argv
    fn = signature_only if "--negative" in sys.argv else decide
    bad = verify_sums()
    if bad:
        print("fixtures do not match SHA256SUMS:", ", ".join(bad))
        return 2
    policy = load("fixtures/policy.json")
    exp = load("expected.json")
    ok = total = 0
    print(f"{'case':6} {'evidence':18} {'expected':18} authority   rows")
    for cid, e in exp["cases"].items():
        verdict, reason = fn(load(f"fixtures/cases/{cid}.json"), policy)
        match = (verdict, reason) == (e["evidence"], e["reason"]) if fn is decide else verdict == e["evidence"]
        ok += match
        total += 1
        line = f"{cid:6} {verdict:18} {e['evidence']:18} {e['authority'] or '-':11} {e['rows'] or '-'}"
        print(line + ("" if match else "   <-- differs") + (f"   [{reason}]" if verbose else ""))
    for mid, m in exp["mutations"].items():
        case = copy.deepcopy(load(f"fixtures/cases/{m['base']}.json"))
        MUTATIONS[mid](case)
        verdict, reason = fn(case, policy)
        match = (verdict, reason) == (m["evidence"], m["reason"]) if fn is decide else verdict == m["evidence"]
        ok += match
        total += 1
        print(f"{mid:6} {verdict:18} {m['evidence']:18} ({m['base']}: {m['change']})" + ("" if match else "   <-- differs"))
    name = "uc10-drift-signature_only" if fn is signature_only else "uc10-drift"
    print(f"{name}: {ok}/{total}")
    return 0 if ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
