# SIDF v0.1 — initial review

**Review date:** 2026-12-21
**Reviewer:** kris
**Document reviewed:** [SIDF-v0.1-data-schema.md](../SIDF-v0.1-data-schema.md)

Independent first pass over the v0.1 working draft. The document names its own
central weakness in §20: the schema supplies a vocabulary, but the correlation
engine determines whether the system discovers anything genuinely new. These
notes are about how to get from one to the other without building an archive
that passes every audit and finds nothing.

## What v0.1 gets right

- **Separating claim, observation, assessment and forecast** and keeping
  retraction independent of verification. Most intelligence platforms conflate
  these and become unfalsifiable.
- **"Repeated reporting is not independent corroboration"** (§1.1, §7.2, §16) —
  stated in three places, which is the right number for the rule people
  actually break.
- **Bitemporal timestamps spelled out** (§13), including the warning that
  modern models already know historical outcomes, so replay must be
  leak-controlled.
- **Governance as write-path constraints** (§16). Most of it is enforceable
  mechanically rather than by instruction.
- **Worked examples that show the boundaries** — advisory as artifact vs.
  bulletin as product, CVE as entity vs. disclosure as event.

## Where it will go wrong

1. **"Auditable" is easy; "discovery" is hard.** A tidy append-only archive with
   19 typed objects passes every governance criterion and yields zero novel
   signals. The single acceptance test should be defined before storage code:
   on a historical corpus (Log4Shell is the obvious replay), does it surface a
   candidate before the public reference milestone? If it cannot beat a human
   reading the advisory, the schema is decoration.

2. **Independence lineage cannot be recovered later.** `origin_claim_id` chains,
   near-duplicate detection and a stable `lineage_id` must be propagated at
   ingest. Our own intelligence products re-ingested must stay marked
   derivative, or the system corroborates itself.

3. **TLP closure is the non-trivial governance problem.** A derived assessment's
   restrictions are the union of *all* evidence it rests on, not the most
   restrictive single label — and §16.1 requires enforcement during search,
   graph traversal and embedding retrieval. Deny-by-default policy sets computed
   at write, enforced at read including vector search. Start coarse, but real.

4. **Artifacts are untrusted input.** "Source text is untrusted data, not agent
   instructions" needs a mechanical guarantee: no artifact text on any
   instruction path; tool calls only from code paths that never see collected
   text. Test it adversarially.

5. **Physical shape has to be chosen now** because revision semantics cannot be
   retrofitted. Do not build 19 tables: one `object` table (envelope columns +
   `jsonb` extensions), one append-only `revision` table keyed
   (id, revision, recorded_at), one canonical `edge` table, typed views on top.
   `relationship` and `evidence_link` are both edges; pick one canonical store
   or they will diverge as §3.1 warns.

6. **Scope creep disguised as completeness.**
   - 16 scoring dimensions is heavy for a start; anchor and version four
     (severity, urgency, significance, diagnostic value) and add the rest when
     something needs them.
   - Phase 2/3 object types (Condition, Trend, Capability, Topic, Forecast,
     Product, Collection Requirement) are expressible as events, relationships
     and assessments until proven otherwise.
   - MVP set: Source, Artifact, Claim, Observation, Entity, Relationship,
     Evidence Link, Assessment — eight objects, not nineteen.

7. **Small design inconsistency.** Source `reliability` (A–F) is a field on
   Source but is also described as contextual and linked to assessment history;
   the same applies to Claim `information_credibility`. The authoritative value
   is an Assessment and the field is a materialized view — the document states
   that rule for hypotheses and relationships but not globally. Make it one
   global rule: any mutable judgment field is a view of the latest Assessment.

## Suggested build order

1. **Ingest + replay, frozen corpus.** Log4Shell public artifacts → Source,
   Artifact, Claim, Observation, Entity, Relationship, Evidence Link; lineage
   propagation; the eight MVP objects. Success = a defensible timestamp for
   when the system had enough claims to flag widespread exploitation.
2. **Candidate generation without ML.** Blocking keys (shared CVE, domain,
   entity, time window), rarity via IDF, independent-lineage count as distinct
   `lineage_id`. Classical record linkage before statistics.
3. **Evaluation harness before the analysis layer.** Labeled historical
   scenarios, leakage controls, Brier loss for resolved forecasts, false
   discovery rate on evaluated discoveries.
4. **Hypotheses with alternatives, a separate challenger seat**, then forecasts
   and products.

## One-line version

Protect the epistemic discipline in v0.1, cut its breadth to eight objects, and
spend the saved effort on lineage, policy closure and a replay test that can
fail.
