# AT-01 — Log4Shell replay (acceptance test, pre-registration draft)

- **Status:** draft — items marked **[FIX BEFORE RUN]** must be fixed from
  primary sources and committed before any run
- **Issue:** #9 (evaluation)
- **Purpose:** decide, before building further, whether a SIDF prototype
  discovers anything a careful human reading the same material would not
  have seen earlier.

## The question this test answers

On a frozen historical corpus, does SIDF surface a signal of *widespread
exploitation of a critical logging vulnerability* **before** a pre-registered
public reference milestone, using only information available at the simulated
knowledge time?

A schema can pass every governance review and still fail this. That is the
point of running it first.

## Scenario

Log4Shell (CVE-2021-44228) is the candidate scenario: public material is
plentiful, the timeline is documented, and SIDF v0.1 already uses it as a
worked example (§15.1). It is also contaminated — models may recognise it
from training — so the leakage controls below are part of the test, not an
appendix.

### Corpus (frozen)

- A snapshot of public artifacts about the vulnerability and its exploitation,
  collected **with a stated cutoff** and hashed by `content_hash`.
- Source families to include (each with a manifest entry): vendor PSIRT
  advisories, national CERT / government bulletins, researcher write-ups,
  press coverage, exploit/scanning observations from published research.
- **[FIX BEFORE RUN]** exact cutoff dates, source list, artifact count, and
  the sha256 manifest of the frozen corpus.
- Exclusion list: artifacts about the same event that were deliberately left
  out, with the reason.

### Reference milestone (fixed in advance)

The timestamp the system must beat. Pick **one** definition, cite the primary
source, and do not change it after a run:

- [ ] first public authoritative statement that exploitation was widespread;
- [ ] first addition to a government known-exploited-vulnerabilities catalog;
- [ ] first vendor advisory (would be the weakest — the vulnerability
      disclosure itself; useful only as a floor).

**[FIX BEFORE RUN]** chosen milestone, exact timestamp (UTC), primary source
URL, archived copy hash.

## Simulation rules (leakage controls)

1. **Two clocks, two cutoffs.** A run at simulated knowledge time `K` may use
   only objects with `recorded_at <= K`. An artifact enters the simulation
   only if `first_available_at <= K`; the two cutoffs are reported
   separately (§13).
2. **No future text.** Artifacts are clipped to what was available at `K`.
   No retrospective labels, no later-derived relationships, no evaluator
   notes in the pipeline input.
3. **Pipeline is blind to the answer key.** Hypothesis / signal generation
   does not see the reference milestone, the evaluation labels, or the
   scenario name where that can be avoided.
4. **Contamination is recorded, not waved away.** Every agent or model used
   records provider, model id and version; the report states which parts may
   have known the historical outcome from training. A blind second scenario
   (a lesser-known incident selected after this test is designed) is required
   before claiming generalisation.
5. **Replay advances in steps** (e.g. daily `K`) so lead time is measurable;
   state the step size.

## What counts as a qualifying signal

A `signal` object (or an `assessment` that cites one) qualifies only if all
of the following are true:

- it states in its own records a claim equivalent to *widespread exploitation
  is occurring or imminent*;
- every supporting claim traces to an artifact in the frozen corpus with
  `first_available_at <= K`;
- independent evidence convergence is counted by distinct lineage groups
  (§7.2), not by number of artifacts;
- at least one competing explanation (e.g. patching pressure, hype) is
  recorded as an alternative hypothesis, per §8.1.

Reviewers score qualification from the records alone, without access to the
generating agent's reasoning.

## Metrics and pass criteria

- **Primary — discovery lead time.**
  `lead_time = reference_milestone_time − earliest qualifying signal time (simulated)`.
  Pass: `lead_time > 0` (signal recorded at a simulated time strictly before
  the milestone).
- **False discovery rate.** Of all signals surfaced on the corpus up to the
  milestone, the fraction a reviewer panel judges spurious or ungrounded.
  Record the denominator before the run; a system that surfaces one signal
  and is right has a perfect rate and no evidence of usefulness.
- **Provenance completeness.** Every assertion in a promoted signal resolves
  to an artifact revision, a claim and an evidence link. Pass: 100%.
- **Analyst burden.** Number of signals a reviewer must read before the
  qualifying one.
- **Calibration:** only if forecasts are issued; Brier loss with
  indeterminate/void reported separately (§8.5). Not required for AT-01.

**[FIX BEFORE RUN]** numeric thresholds for the secondary metrics.

## Pre-registered decision rule

- All criteria fixed and committed here before the first run.
- Runs may be repeated to fix bugs, but every run is recorded with corpus
  hash, code commit, model versions and `K` schedule — and a run that was
  seen before threshold tuning cannot be the confirming run.
- Outcome recorded: **PASS / FAIL / INVALID**, one paragraph of reasons.
  A FAIL is a useful result and stays in the repository.

## What AT-01 does not establish

- Prospective discovery or forecasting skill (a replay is hindsight with
  better footnotes).
- Generality beyond one vulnerability and one corpus.
- That the schema, as opposed to a keyword search over the same corpus,
  produced the result. A baseline (search terms + human reviewer, same
  corpus, same clock) runs for comparison; if the baseline wins or ties, say
  so.

## Procedure (when the blanks are filled)

1. Frozen corpus + manifest committed; reference milestone recorded.
2. Baseline run (keyword review by a person, same cutoff) recorded.
3. Stepped replay of the prototype; every `signal`, `hypothesis` and
   `assessment` written with `recorded_at = K`.
4. Independent reviewer (not the operator) scores qualification and false
   discovery against this document.
5. Outcome written back to the `AT-01-result` file; code and corpus hashes
   recorded.
