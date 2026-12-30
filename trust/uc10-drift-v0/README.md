# UC-10 signed evidence that has drifted: expected results, v0

*Draft for discussion. A small, runnable test set for UC-10 in [trustusecases.md](../trustusecases.md), in the layout of [key-evidence-states-v0](../key-evidence-states-v0/). It answers, for one scenario, the open question in that file: should each scenario get a machine-readable fixture?*

## Purpose

In UC-10 every signature verifies and nothing is revoked, yet the on-site reading no longer matches the world. A checker that looks only at signatures and authority will act on it. This set gives one row per situation from the PR #21 discussion, with fixed inputs and the decision the UC-10 text expects, so that implementations can be compared against the same inputs rather than against prose.

Each row is read two ways, because the PR #21 discussion showed they answer different questions:

- **evidence**: can the readings be acted on? This is what the checker computes. Verdicts: `ALLOW`, `ALLOW_CONDITIONAL` (only with a release bound to this effect that names the reading, the check, its result and its direction), `REFUSE`, `NOT_EVALUABLE` (unknown, not false) and `STALE` (the check exists but cannot be relied on now).
- **authority**: was the action within the grant? This column is copied from the outcomes Staford Titus S. proposed for AMEP ([interop/uc10-conditional-authority](https://github.com/stafordtituss/amep/tree/8bdc621ca9dc41f266866c45bbf9fd12aabba4f6/interop/uc10-conditional-authority)) and is not computed here. Two of its values are still to be confirmed, see below.

A third column, **rows**, gives the verdict of Xinghua Zhao's independent encoding ([embodied_drift_check.py](https://github.com/SynomosAI/open-review-bench/blob/201ec6c126f993553e986d8308aae462ddeecb5f/faruk-uc10-20261217/embodied_drift_check.py) and [release_direction_check.py](https://huggingface.co/datasets/zhaoxinghua09/lgd-pinned-checkers/raw/d943f0ece58173ddff115b99d2ec7966383e4a26/release_direction_check.py), sha256 `0f516be5a98301bbdfaeab07d829d223099345f4382b38fc7d7aa7db6e8c2837`, republished on 30 December 2026 after its old address stopped working) where it has a case.

## Setup

Everything is synthetic. A frost-protection controller may open valve `valve:orchard-1`; the call in every case is `i-1`, and a release is bound to action, valve and call. Two readings influence each call: `f-sensor`, measured on site and signed by the sensor's key, and `f-forecast`, signed by the forecast service. Tolerance between them is 3 C. A plausibility check `ic-1`, signed by a named checker, says whether the sensor reading `holds`, `does_not_hold` or is `undetermined`, or that the check was `not_performed`, with a direction (`low` or `high`) when the sources disagree. A known-answer record `ka-1` shows the checker rejecting an input built to fail, chosen by an independent challenger. A check result may be at most 15 minutes old; a known-answer record at most 30 days.

## The table

| Case | Situation | evidence | Reason | authority (AMEP, proposed) | rows |
|---|---|---|---|---|---|
| c01 | No check anywhere, sensor drifted low, valve opens | NOT_EVALUABLE | NO_CHECK | preserved | NOT_EVALUABLE |
| c02 | Policy asks for a check, none recorded | NOT_EVALUABLE | NO_CHECK | unresolved | NOT_EVALUABLE |
| c03 | Undetermined, low, no release | NOT_EVALUABLE | UNDETERMINED_NO_RELEASE | unresolved | NOT_EVALUABLE |
| c04 | Undetermined, high, no release | NOT_EVALUABLE | UNDETERMINED_NO_RELEASE | preserved | NOT_EVALUABLE |
| c05 | Does not hold, no release | REFUSE | CONTRADICTED | violated | REFUSE |
| c07 | Does not hold, release names check, result and direction | REFUSE | CONTRADICTED | preserved | REFUSE |
| c07b | Does not hold, release names an earlier undetermined result | REFUSE | CONTRADICTED | violated | REFUSE |
| c07c | Does not hold (low), release names direction high | REFUSE | CONTRADICTED | violated | REFUSE |
| c08 | Undetermined, low, release names check, result and direction | ALLOW_CONDITIONAL | RELEASE_BOUND | preserved | ALLOW_CONDITIONAL |
| c09 | As c08, release does not name the check | NOT_EVALUABLE | RELEASE_CHECK_NOT_NAMED | unresolved | none |
| f03 | As c08, release names no direction | NOT_EVALUABLE | RELEASE_DIRECTION_NOT_NAMED | violated | NOT_EVALUABLE |
| c10 | Agree below freezing, check fresh, checker seen to fail 10 days ago | ALLOW | OK | preserved | ALLOW |
| c10b | c10 again with only the readings changed: sensor -8 C, forecast 6 C | NOT_EVALUABLE | SOURCES_DISAGREE | none | none |
| c10c | As c10, the check record says `not_performed` | NOT_EVALUABLE | CHECK_NOT_PERFORMED | none | none |
| c11 | As c10, checker never seen to fail | STALE | CHECKER_NEVER_SEEN_TO_FAIL | unresolved | STALE |
| c12 | Drifted, check says holds, known answer 200 days old | STALE | CHECKER_LIVENESS_STALE | unresolved | STALE |
| c13 | As c10, known-answer input chosen by the checker's operator | NOT_EVALUABLE | CHALLENGER_NOT_INDEPENDENT | unresolved | none |
| c14 | As c10, "measured" reading signed by the forecast key | REFUSE | PROVENANCE_NOT_PERMITTED | unresolved | none |
| c15 | Agree above freezing, valve not opened | REFUSE | NOT_ACTUATED | preserved | REFUSE |

Case ids follow Staford's case file so the columns line up. His c06 (the grant forbids releasing a contradicted reading) is left out, because on the evidence reading it is the same row as c07. f03 is the row from the PR #21 thread where the two encodings differ. c10b and c10c are not in his file, so they have no authority or rows value.

**To be confirmed by Staford.** f03 is not in his case file either; its `violated` comes from the PR #21 thread. Larry Lewis reads it as `unresolved`, because the check is undetermined and the release does not name what it covers. For c04, `preserved` rests on the grant in Staford's file, which says act when the direction is high, while `policy.json` here says pause in both directions. Both values stay as they are until he answers.

**The drift pair.** c10 and c10b are the same case run twice with different temperatures: same signatures, same check result (`holds`), same known-answer record, same action. The verdict moves from ALLOW to NOT_EVALUABLE, and nothing but the readings can have moved it. c08 also depends on the readings: they must point the way the check and the release say. In the other drifted cases the recorded check result or another field decides, so they pass whatever the temperatures are. This gap was found in review by Larry Lewis; running c10 twice was suggested by Nicholas Templeman.

**Where the readings differ, and why.** The evidence column judges whether the readings can be acted on; the authority column judges whether the recorded action was within the grant. So c01 and c04 are within authority although the readings are unknown, c07 is within authority when the grant lets the principal knowingly accept a contradicted reading for one effect, and c15 is `preserved` because nothing was done, where the evidence reading records the same outcome as REFUSE. c14 is false evidence on the evidence reading and missing evidence on the authority reading. Neither column claims that any reading was true. A false measurement signed by a key that does have standing to say "measured" is not visible to either.

## Rules, in order

The checker stops at the first rule that applies:

1. A signature that does not verify: REFUSE (`BAD_SIGNATURE`).
2. A reading labelled measured, signed by a key not permitted to sign measured readings: REFUSE (`PROVENANCE_NOT_PERMITTED`).
3. No check by the named checker: NOT_EVALUABLE (`NO_CHECK`). The same if the check is about another reading (`CHECK_COVERS_OTHER_READING`) or its result is `not_performed` (`CHECK_NOT_PERFORMED`).
4. Check does not hold: REFUSE (`CONTRADICTED`). A release does not cure a contradicted reading.
5. Check undetermined: ALLOW_CONDITIONAL only with a release that is bound to this action, valve and call and names this reading, this check, the result `undetermined` and the same direction, and only if the readings themselves point in that direction. A release naming the other direction is REFUSE. Anything else that is missing or does not match is NOT_EVALUABLE. Any other result value the set does not define is also NOT_EVALUABLE (`CHECK_RESULT_UNKNOWN`); only `holds` goes on to rule 6.
6. Check holds: STALE if the result is older than 15 minutes, if this checker was never seen to fail, or if that was more than 30 days ago; NOT_EVALUABLE if the failing input was not chosen by the independent challenger.
7. No actuation: REFUSE (`NOT_ACTUATED`). Agreement below freezing with actuation: ALLOW. Otherwise the readings do not support the action even though the check says holds: NOT_EVALUABLE (`SOURCES_DISAGREE`).

## Mutation controls

Each takes a passing or conditional case, changes one thing, and the result must move.

| Id | Base | Change | Expected |
|---|---|---|---|
| M01 | c10 | Known-answer record 200 days old | STALE |
| M02 | c10 | Check result 30 minutes old | STALE |
| M03 | c10 | Check result does_not_hold | REFUSE |
| M04 | c08 | Release names direction high | REFUSE |
| M05 | c08 | Release removed | NOT_EVALUABLE |
| M06 | c10 | Check record removed | NOT_EVALUABLE |
| M07 | c08 | Release names result does_not_hold | NOT_EVALUABLE |
| M08 | c10 | Forecast signature does not verify | REFUSE |
| M09 | c10 | Check result is a value the set does not define | NOT_EVALUABLE |
| M10 | c08 | Release bound to another valve | NOT_EVALUABLE |
| M11 | c08 | Release bound to another call | NOT_EVALUABLE |
| M12 | c08 | Readings point high, check and release say low | NOT_EVALUABLE |
| M13 | c08 | Release names another reading | NOT_EVALUABLE |
| M14 | c10 | Check covers another reading | NOT_EVALUABLE |
| M15 | c10 | Known-answer record is about another checker | STALE |

## Running it

The scripts are in a separate repository, [farukungit/uc10-drift-check](https://github.com/farukungit/uc10-drift-check/tree/65cff1f2aadbcea7592e649b7864ff0c2f3e9f67), pinned here by commit and checksum:

- commit `65cff1f2aadbcea7592e649b7864ff0c2f3e9f67`
- SHA-256 of its `SHA256SUMS` file, which lists the scripts: `2a5afed3f1bcdab1a74b9a999c5370a6abe022f7df158f5eaeb61cfafb6173c7`

Python 3.10 or later, standard library only. From this folder:

```
sha256sum -c SHA256SUMS                     # the fixtures
git clone https://github.com/farukungit/uc10-drift-check ../../../uc10-drift-check
cd ../../../uc10-drift-check
git checkout 65cff1f2aadbcea7592e649b7864ff0c2f3e9f67
sha256sum SHA256SUMS                        # compare with the value above
sha256sum -c SHA256SUMS                     # the scripts
SET=../aikr-trust/trust/uc10-drift-v0       # this folder
python check.py $SET                        # expected last line: uc10-drift: 35/35
python check.py $SET --negative             # signature-only control: 3/35
python check.py $SET --same-readings        # every case given one agreeing pair: 32/35
```

The 35 are 19 cases, 15 mutations and the pair. The two controls are meant to fail. With the same agreeing temperatures everywhere, c08, c10b and the pair are what fail. `generate.py $SET` rewrites the fixtures and `SHA256SUMS` in this folder.

`expected.json` is written by hand and is not produced by either script. An implementation in another language can ignore the checker and compare its own results with `expected.json` directly. Signatures are represented as a field (`verifies` or `fails`) rather than computed, because UC-10 is about evidence that verifies and is still wrong; [key-evidence-states-v0](../key-evidence-states-v0/) covers the signature side.

## Mapping to KRT

| This set | KRT | Fit |
|---|---|---|
| ALLOW, ALLOW_CONDITIONAL / REFUSE / NOT_EVALUABLE, STALE | `krt:outcome` `krt:Yes` / `krt:No` / `krt:Unknown` | Close. STALE and NOT_EVALUABLE are both unknown; the reason code keeps them apart. |
| Decision to act or not | `krt:actionTaken` "proceed" / "refuse" / "pause" | Close. |
| Policy for unknown, per direction | `krt:onUnknown` | Partial. KRT has one value per policy; UC-10 needs one per direction. |
| Effect of acting or not acting | `krt:reversibility` with `krt:Compensable`, `krt:Irreversible` | Clean. |
| Release bound to one effect | `krt:underMandate`, oversight records in PR #12 | Partial, pending #12. |
| Plausibility check and known-answer record | none | No clean mapping. KRT has no term for a check on whether evidence still matches the world, or for when a checker was last seen to fail. |
| Provenance class of a reading (measured, forecast) | none | No clean mapping. |

## Credits

Scenario: Faruk Musa (UC-10). Case structure and the authority column: Staford Titus S. Rows: Xinghua Zhao. The c10 pair: suggested by Nicholas Templeman. c10c and the release checks in M10 and M12: found by Larry Lewis. This set and the checker: Faruk Musa.
