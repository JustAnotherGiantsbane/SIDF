# Security Intelligence and Discovery Framework (SIDF)

**Version:** 0.1 — Logical schema and design proposal  
**Date:** 2026-12-21  
**Status:** Working draft for review; not an implementation specification

## 1. Purpose and scope

SIDF is a cross-domain security intelligence discovery engine that maintains an auditable historical intelligence repository. Its primary purpose is **discovery through correlation**, not news aggregation or event tracking alone.

Cybersecurity is one intelligence domain, not the boundary of collection. Information about corporate changes, physical infrastructure, economics, geopolitics, technology and other subjects may become security-relevant only after correlation with other information.

The framework should support:

- Situational awareness and historical intelligence retrieval.
- Operational and strategic security intelligence.
- Directed discovery: investigating known unknowns through explicit collection requirements.
- Undirected discovery: identifying unknown unknowns through emerging patterns.
- Weak-signal detection, cross-domain correlation and dependency analysis.
- Hypothesis generation, competing explanations and independent challenge.
- Retrospective reanalysis, early warning and testable forecasts.
- Auditable intelligence products with explicit uncertainty and source handling.

### 1.1 Design principles

1. Information need not be significant, confirmed or immediately actionable to be worth recording; collection must nevertheless remain within authorized scope and retention rules.
2. Preserve source material, observations, claims, interpretations and predictions separately.
3. A relationship is an intelligence object in its own right, with evidence, uncertainty and temporal validity.
4. Correlation is not causation. Similarity, temporal proximity and shared dependencies are not proof of coordination or attribution.
5. Repeated reporting is not independent corroboration.
6. Unknown, unverified, disputed and false are distinct states.
7. Confidence, likelihood, impact and urgency must remain independent.
8. Historical intelligence must be available for reassessment without silently rewriting prior conclusions.
9. Intelligence discovery must explicitly seek competing explanations and contradictory evidence.
10. Privacy, authorization, source protection, access controls and dissemination restrictions are first-class requirements.

### 1.2 Target maturity

| Level | Capability |
|---|---|
| 1 — Observer | Collects and records information. |
| 2 — Correlator | Identifies candidate relationships. |
| 3 — Analyst | Interprets patterns and generates hypotheses. |
| 4 — Forecaster | Issues measurable predictions and evaluates outcomes. |
| 5 — Investigator | Identifies gaps and pursues authorized collection to resolve them. |
| 6 — Challenger | Independently challenges assessments, assumptions and collection biases. |

Design for level 6, even if the first implementation only reaches levels 2–3. This is a target architecture, not authorization for unrestricted collection or autonomous action.

## 2. Logical architecture

The system separates **what we collect, what we know, what we believe and what we predict**.

| Layer | Core object types | Count |
|---|---|---:|
| Collection | Source, Artifact | 2 |
| Evidence | Claim, Observation | 2 |
| Knowledge | Entity, Event, Condition, Trend, Capability, Topic | 6 |
| Correlation | Relationship, Evidence Link, Signal | 3 |
| Analysis | Hypothesis, Assessment, Intelligence Gap, Collection Requirement, Forecast, Intelligence Product | 6 |
| **Total** | | **19** |

These are logical object types, not a mandate for 19 database tables. The core model is database-agnostic and graph-oriented.

```mermaid
flowchart TD
    S[Source] --> A[Artifact]
    A --> C[Claim]
    A --> O[Observation]
    C --> L[Evidence Link]
    O --> L
    L --> K[Entities / Events / Conditions / Trends / Capabilities / Topics]
    L --> R[Relationship]
    K --> R
    K --> SG[Signal]
    R --> SG
    SG --> H[Hypothesis]
    L --> H
    H --> AS[Assessment]
    H --> G[Intelligence Gap]
    G --> Q[Collection Requirement]
    Q --> A
    H --> F[Forecast]
    AS --> P[Intelligence Product]
    F --> P
    A -. new evidence / reanalysis .-> AS
```

The diagram represents processing and logical connections, not exclusive ownership or foreign-key cardinality. Many objects can reference many others.

## 3. Universal object envelope

All 19 object types inherit a common envelope. Type-specific fields extend it. Names and types are proposed; requiredness, cardinality and validation rules must be finalized before implementation.

| Field | Proposed type | Description |
|---|---|---|
| `id` | UUID | Immutable object identifier, independent of title or classification. |
| `object_type` | Enum | One of the 19 core object types. |
| `schema_version` | String | Schema compatibility version. |
| `revision` | Integer | Monotonically increasing object revision. |
| `title` | String | Human-readable name. |
| `description` | Text | Description or summary. |
| `domains` | Enum[] | Applicable intelligence domains. |
| `tags` | String[] | Flexible classification. |
| `created_at` | Timestamp | First record creation. |
| `updated_at` | Timestamp | Latest update to the current representation. |
| `recorded_at` | Timestamp | When this revision entered the system. |
| `created_by` | Reference | Human, agent or process responsible. |
| `valid_from` | Timestamp / null | Beginning of real-world validity where applicable. |
| `valid_until` | Timestamp / null | End of real-world validity where applicable. |
| `record_status` | Enum | Active, archived, superseded, merged. |
| `tlp` | Enum / null | Source-authorized TLP marking, where applicable. |
| `access_policy` | Reference | Access, handling, retention and dissemination policy. |
| `provenance` | Reference[] | Supporting sources, evidence or processing records. |
| `supersedes` | Reference / null | Prior object or revision superseded. |
| `extensions` | JSON | Validated domain-specific extension attributes. |

### 3.1 Conventions

- Unknown values remain null or explicitly unknown; never substitute zero, false or an invented date.
- Use UTC timestamps for machine storage; preserve source timezone and time precision when material.
- A reference identifies another object. An evidence reference should pin the revision used when reproducing an assessment.
- Human-readable examples such as `HYP-001` are display aliases, not replacements for immutable UUIDs.
- `record_status` is an administrative lifecycle state, not a statement about truth or current threat activity.
- Object revisions and assessment history are append-only under ordinary operations. Authorized retention, deletion and redaction requirements must still be supported and audited.
- Repeated fields in type-specific definitions, such as `valid_from`, inherit the envelope rather than creating competing fields.
- References that duplicate graph edges are logical convenience views; physical implementation should establish a canonical representation to prevent divergence.

## 4. Collection layer

### 4.1 Source (`source`)

The originator, publisher, collection channel or provider of information. Source reliability is contextual: expertise in malware analysis does not automatically imply expertise in geopolitical attribution.

| Field | Description |
|---|---|
| `source_type` | Government, ISAC, vendor, researcher, affected organization, media, intelligence provider, threat actor, community, sensor, confidential source, analyst, etc. |
| `name` | Source name. |
| `owner_entity_id` | Entity controlling or operating the source, if known. |
| `uri` | Source location, if permitted to store. |
| `reliability` | Contextual A–F reliability assessment; link to assessment history. |
| `historical_accuracy` | Measured historical accuracy, including methodology and sample limitations. |
| `expertise_domains` | Areas of demonstrated expertise. |
| `known_biases` | Assessed biases, incentives or motivations. |
| `collection_method` | API, RSS, email, manual, crawler, telemetry, etc. |
| `collection_frequency` | Expected collection interval. |
| `coverage` | Geographic, sectoral, temporal and subject coverage. |
| `last_collected_at` | Last successful collection. |

### 4.2 Artifact (`artifact`)

The actual material obtained from a source, preserved independently of its interpretation.

| Field | Description |
|---|---|
| `source_id` | Publishing or originating source. |
| `artifact_type` | Article, advisory, bulletin, email, forum post, image, document, dataset, sensor record, etc. |
| `original_uri` | Original location, if available and authorized. |
| `content_ref` | Location of preserved content or authorized evidence snapshot. |
| `content_hash` | Integrity verification and exact-content deduplication. |
| `mime_type` | Content format. |
| `language` | Original language. |
| `published_at` | Publication time. |
| `first_available_at` | Earliest defensible known availability. |
| `collected_at` | Collection time. |
| `original_artifact_ids` | Upstream material cited or reproduced. |
| `extraction_status` | Pending, processed, partial, failed. |
| `authenticity_status` | Unknown, validated, suspected manipulation, invalidated. |

Fifteen sites repeating the same original report may yield fifteen artifacts but only one independent evidence lineage. A content hash detects exact duplicates; near-duplicate detection and origin tracing are separate processes.

### 4.3 Source taxonomy

| Source category | Examples |
|---|---|
| Government / CERT | CISA, FBI, national CERTs, public authorities. |
| ISAC / ISAO | Sector information-sharing organizations, restricted bulletins. |
| Vendor | PSIRT notification, product security advisory. |
| Affected organization | Breach disclosure, regulatory filing, customer notification. |
| Researcher / academia | Technical research, papers, research blogs. |
| Intelligence provider | Commercial threat or risk intelligence. |
| Journalism | News coverage and investigative reporting. |
| Threat actor | Claims on leak sites, forums or extortion communications. |
| Community | Social media, mailing lists, discussion forums. |
| Direct observation | Authorized telemetry, monitoring, honeypots, investigations. |
| Confidential source | Authorized private tips and restricted contacts. |
| Analyst / agent | Human or AI inference, clearly marked as analysis rather than original evidence. |

Publication format is independent of source type: bulletin, advisory, flash alert, intelligence report, article, social post, leak listing, vulnerability record, regulatory filing, research paper, dataset and sensor record.

An ISAC notification is an artifact, not automatically a new real-world event. If issuance itself is analytically important, it can also be represented as an event linked to the artifact.

## 5. Evidence layer

### 5.1 Claim (`claim`)

An assertion made by a source, whether or not it is true. Claims should be atomic enough to verify independently.

| Field | Description |
|---|---|
| `artifact_id` | Artifact containing the claim. |
| `claimant_id` | Entity making the assertion, where known. |
| `claim_text` | Original assertion or permitted excerpt. |
| `normalized_claim` | Independently assessable normalized statement. |
| `subject_id` | Subject of assertion. |
| `predicate` | What is being asserted. |
| `object_id` / `value` | Entity reference or typed literal value asserted. |
| `asserted_at` | When assertion was made. |
| `referenced_time` | Period to which it applies, including uncertainty. |
| `verification_status` | Unverified, corroborated, confirmed, disputed, refuted; retain retraction separately. |
| `information_credibility` | Proposed 1–6 credibility assessment. |
| `evidence_location` | Page, paragraph, timestamp or text offset in artifact. |
| `origin_claim_id` | Original claim, if derivative. |
| `retraction_status` | Not known to be retracted, retracted, partially retracted. |

A ransomware announcement might assert that a company was compromised, that two terabytes were stolen and that a demand was issued. These are separate claims with potentially different verification outcomes.

Retraction is not itself proof a claim was false. Keeping retraction separate from verification is a proposed refinement to the initial workshop taxonomy.

### 5.2 Observation (`observation`)

A recorded measurement or directly witnessed occurrence. Observation describes what was seen, not why it happened.

| Field | Description |
|---|---|
| `observer_id` | Source or system making the observation. |
| `artifact_id` | Supporting raw evidence. |
| `observation_type` | Technical, physical, financial, behavioral, environmental, etc. |
| `observed_from` | Beginning of observation. |
| `observed_until` | End of observation. |
| `observable` | What was measured or witnessed. |
| `value` | Typed observed value. |
| `unit` | Unit of measurement. |
| `location` | Physical or logical location. |
| `collection_method` | How observation was obtained. |
| `measurement_quality` | Reliability, coverage and limitations. |
| `related_entity_ids` | Entities involved. |
| `baseline_ref` | Relevant historical baseline. |

Example: monitoring records that a domain stopped resolving. The observation does not establish the cause. A third party reporting that it observed this is initially a claim; represent the underlying observation only with appropriately attributable evidence. An AI inference is not an observation.

## 6. Knowledge layer

### 6.1 Entity (`entity`)

A persistent, identifiable person, organization, object, place or concept.

| Field | Description |
|---|---|
| `entity_type` | Controlled entity classification. |
| `canonical_name` | Primary name. |
| `aliases` | Alternative names, spellings or historical names. |
| `external_identifiers` | Namespaced external identifiers, such as CVE, LEI, ticker, ATT&CK ID. |
| `jurisdictions` | Relevant jurisdictions. |
| `locations` | Associated locations. |
| `sectors` | Relevant industries. |
| `attributes` | Validated entity-type-specific characteristics. |
| `resolution_confidence` | Confidence that identity resolution is correct. |
| `first_seen_at` | Earliest known appearance in collection. |
| `last_seen_at` | Most recent appearance. |
| `merged_into` | Canonical entity if deduplicated. |

Initial entity taxonomy:

- People and organizations: person, organization, government, threat actor, criminal group, military unit, industry.
- Geography and facilities: country, geographic region, physical facility, critical infrastructure.
- Technology: technology, software product, hardware product, vulnerability, malware, tool, technique, digital infrastructure, data asset.
- Economic and legal: commodity, financial instrument, legislation.
- Informational: information narrative.

Ownership, dependencies, affiliations and other evolving associations should be represented by evidence-bearing relationships. Aliases alone must not establish identity; preserve uncertain matches and make merges reversible.

### 6.2 Event (`event`)

A discrete actual or alleged occurrence. An event may be a brief incident or a bounded occurrence spanning a longer period.

| Field | Description |
|---|---|
| `event_type` | Primary event category. |
| `event_subtype` | Specific occurrence classification. |
| `secondary_types` | Other applicable classifications. |
| `occurred_from` | Known or estimated beginning. |
| `occurred_until` | Known or estimated end. |
| `time_precision` | Exact, approximate, day, month, year, unknown, etc. |
| `discovered_at` | When occurrence was first discovered, where known. |
| `disclosed_at` | When disclosed. |
| `location_ids` | Affected geographic or logical locations. |
| `participants` | Entity references with participant roles. |
| `occurrence_status` | Alleged, suspected, confirmed, disputed, refuted. |
| `event_status` | Emerging, ongoing, concluded, unknown. |
| `actual_impacts` | Established consequences, with evidence. |
| `potential_impacts` | Possible consequences, explicitly distinguished from actual impacts. |
| `parent_event_id` | Larger event, if applicable. |
| `topic_ids` | Associated intelligence topics. |
| `evidence_ids` | Supporting claims and observations; use evidence links for analytical roles. |

Participant roles include victim, attacker, suspected attacker, affected supplier, investigator, regulator, observer and responder. Role assertions themselves can be uncertain.

### 6.3 Condition (`condition`)

A persistent state of the world rather than a discrete occurrence.

| Field | Description |
|---|---|
| `condition_type` | Exposure, dependency, instability, shortage, concentration, readiness, declared intent, etc. |
| `subject_id` | Entity experiencing the condition. |
| `state` | Description of the condition. |
| `magnitude` | Measured extent, including unit or scale. |
| `valid_from` | When condition began. |
| `valid_until` | When condition ended, if known. |
| `persistence` | Temporary, recurring, chronic, structural. |
| `contributing_factors` | Associated entities, events or conditions. |
| `review_at` | When reassessment is required. |

A country's dependence on a single electricity supplier is a condition. That supplier going offline is an event. An actor's stated intent may be represented as a condition linked to its original claim; inferred intent remains an assessment.

### 6.4 Trend (`trend`)

An established or emerging pattern of change over time.

| Field | Description |
|---|---|
| `metric` | What is changing. |
| `direction` | Increasing, decreasing, stable, oscillating, unknown. |
| `rate_of_change` | Speed of change, including unit. |
| `baseline_period` | Historical comparison period. |
| `measurement_period` | Current measurement window. |
| `sample_size` | Number of contributing observations. |
| `denominator` | Relevant population or exposure. |
| `data_series_ref` | Underlying time series. |
| `methodology` | Calculation and sampling method. |
| `anomaly_score` | Deviation from expected baseline. |
| `affected_entities` | Entities associated with the trend. |
| `limitations` | Coverage, uncertainty and sampling limitations. |

An increase in reports is not necessarily an increase in real-world activity. Changes in collection coverage, publication behavior or source availability can explain apparent trends.

### 6.5 Capability (`capability`)

The demonstrated, claimed or assessed ability of an entity to do something.

| Field | Description |
|---|---|
| `holder_id` | Entity possessing capability. |
| `capability_type` | Cyber, physical, military, financial, technical, logistical, etc. |
| `capability_description` | Nature of capability. |
| `maturity` | Conceptual, experimental, operational, established. |
| `validation_status` | Claimed, assessed, demonstrated. |
| `first_demonstrated_at` | First documented demonstration. |
| `prerequisites` | Required resources or conditions. |
| `limitations` | Known constraints. |
| `evidence_ids` | Supporting intelligence. |

Capability and intent are independent. Ability does not establish desire, authorization or action.

### 6.6 Topic (`topic`)

A logical collection of related intelligence, without requiring a conclusion or established threat.

| Field | Description |
|---|---|
| `topic_type` | Crisis, campaign, watchlist, research, emerging issue. |
| `scope` | Definition of membership. |
| `member_ids` | Associated intelligence objects. |
| `parent_topic_id` | Hierarchical grouping. |
| `monitoring_status` | Active, dormant, closed. |
| `priority` | Collection and analytical priority. |
| `last_activity_at` | Most recent associated development. |

Examples: Log4Shell crisis, telecommunications sector security, AI supply-chain threats. A campaign may be an event or related collection of events; a topic is the analytical grouping rather than the campaign itself.

## 7. Correlation layer

### 7.1 Relationship (`relationship`)

A known, suspected or inferred connection between two compatible intelligence objects. Relationships are independently addressable and may themselves be assessed.

| Field | Description |
|---|---|
| `subject_id` | Originating object. |
| `predicate` | Nature of connection. |
| `object_id` | Destination object. |
| `relationship_family` | Dependency, causal, temporal, organizational, etc. |
| `directionality` | Directed or symmetric. |
| `relationship_status` | Proposed, corroborated, established, disputed, refuted. |
| `confidence` | Confidence in the relationship. |
| `strength` | Magnitude, where meaningful; specify scale and method. |
| `discovery_method` | Rule, graph traversal, statistical, semantic, analyst, etc. |
| `explanation` | Why relationship was proposed or established. |
| `evidence_ids` | Evidence supporting or challenging the relationship. |
| `valid_from` | Beginning of real-world validity. |
| `valid_until` | End of real-world validity. |
| `last_validated_at` | Latest verification. |
| `algorithm_version` | Method/version used to discover connection. |

#### Initial predicate vocabulary

| Family | Example predicates |
|---|---|
| Organizational | `owns`, `controls`, `employs`, `partners_with` |
| Dependency | `depends_on`, `supplies`, `uses`, `hosts` |
| Adversarial | `targets`, `compromises`, `exploits`, `opposes` |
| Attribution | `conducted_by`, `claimed_by`, `suspected_of` |
| Temporal | `precedes`, `follows`, `coincides_with` |
| Causal | `causes`, `contributes_to`, `enables`, `triggers` |
| Similarity | `resembles`, `shares_characteristics_with` |
| Geographic | `located_in`, `operates_in`, `originates_from` |
| Hierarchical | `belongs_to`, `part_of`, `variant_of` |
| Predictive | `increases_likelihood_of`, `decreases_likelihood_of`, `indicates` |
| Identity | `same_as`, `possibly_same_as`, `distinct_from` |
| Evidentiary | `supports`, `contradicts`, `corroborates` (see Evidence Link) |

Predicate definitions should eventually specify allowed endpoint types, direction, inverse predicate, symmetry and whether transitive inference is permitted. For example, `resembles` does not imply `same_as`, and `precedes` does not imply `causes`. Evidence-bearing causal and attribution assertions must not be promoted merely because an automated correlation score is high.

### 7.2 Evidence Link (`evidence_link`)

Defines how an individual piece of evidence contributes to a specific conclusion.

| Field | Description |
|---|---|
| `evidence_id` | Claim, observation or other admissible evidence object. |
| `target_id` | Event, relationship, hypothesis, assessment, etc. |
| `evidence_role` | Supports, contradicts, corroborates, contextualizes, neutral. |
| `diagnostic_value` | Ability to distinguish competing explanations. |
| `directness` | Direct, indirect, circumstantial. |
| `independence_group` | Common originating evidence lineage. |
| `weight` | Analytical contribution, if scored. |
| `rationale` | Why evidence contributes to this target. |
| `assessed_by` | Human or agent making evaluation. |
| `assessed_at` | Evaluation time. |

The same observation can support one hypothesis and undermine another. Evidentiary contribution belongs in the link, not as an immutable property of the observation. Analytical products citing one another must not create circular corroboration.

### 7.3 Signal (`signal`)

A potentially meaningful pattern, anomaly or convergence surfaced through correlation, without necessarily establishing an explanation.

| Field | Description |
|---|---|
| `signal_type` | Anomaly, convergence, acceleration, contradiction, novel relationship. |
| `input_ids` | Objects contributing to discovery. |
| `related_entity_ids` | Common entities involved. |
| `correlation_types` | Temporal, behavioral, technological, financial, etc. |
| `detection_method` | Algorithm, rule, agent or analyst. |
| `baseline_ref` | Expected behavior and comparison context. |
| `novelty_score` | How unusual it is. |
| `anomaly_score` | Departure from baseline. |
| `convergence_score` | Degree of independent evidentiary convergence. |
| `momentum_score` | Acceleration of related activity. |
| `discovery_value` | Potential intelligence value. |
| `false_positive_risk` | Plausibility of spurious correlation. |
| `explanation` | Why the signal was surfaced (not necessarily why it occurred). |
| `signal_status` | New, investigating, promoted, dismissed, dormant. |

Record correlation method, inputs, baseline, detector version and analytical rationale so signals can be reproduced or challenged. A signal may be significant even when it has no immediate operational impact.

## 8. Analytical layer

### 8.1 Hypothesis (`hypothesis`)

A testable proposed explanation of collected intelligence. It remains a persistent object rather than a disposable paragraph in a report.

| Field | Description |
|---|---|
| `hypothesis_statement` | Testable assertion. |
| `origin_signal_ids` | Signals prompting hypothesis. |
| `hypothesis_type` | Explanatory, attributional, causal, predictive. |
| `alternative_hypothesis_ids` | Competing explanations. |
| `assumptions` | Underlying assumptions. |
| `likelihood` | Assessed probability or probability band. |
| `confidence` | Strength of analytical foundation. |
| `potential_significance` | Importance if correct. |
| `evidence_link_ids` | Supporting and contradicting evidence. |
| `intelligence_gap_ids` | Unresolved questions. |
| `expected_observations` | What we expect to observe if correct. |
| `disconfirmation_criteria` | What would undermine the hypothesis. |
| `hypothesis_status` | Proposed, investigating, supported, challenged, validated, rejected, dormant. |
| `last_assessed_at` | Most recent review. |
| `next_review_at` | Next scheduled or expected review. |

Every substantive hypothesis should have at least one plausible alternative (including coincidence or an ordinary non-adversarial explanation where applicable) and explicit disconfirmation criteria. Validation requires defined evidence thresholds, not simply agreement among agents.

### 8.2 Assessment (`assessment`)

A point-in-time analytical judgment about an intelligence object, preserving what was believed and why.

| Field | Description |
|---|---|
| `target_id` | Object being assessed. |
| `assessment_type` | Risk, attribution, credibility, impact, hypothesis, forecast, etc. |
| `judgment` | Analytical conclusion. |
| `assessor_id` | Human or AI agent. |
| `likelihood` | Probability judgment, if applicable. |
| `confidence` | Analytical confidence. |
| `rationale` | Basis of judgment. |
| `evidence_link_ids` | Evidence considered, pinned to relevant revisions. |
| `limitations` | Known constraints and collection gaps. |
| `methodology` | Assessment method/version. |
| `information_cutoff_at` | Latest information permitted in analysis. |
| `previous_assessment_id` | Prior judgment. |
| `assessed_at` | Assessment timestamp. |
| `scores` | Versioned multidimensional scores, as defined in Section 12. |

Changes in judgment produce new assessments. Current confidence and likelihood fields on a hypothesis or relationship may be materialized views of its latest assessment, not separate competing sources of truth.

### 8.3 Intelligence Gap (`intelligence_gap`)

A specific unanswered question limiting our understanding.

| Field | Description |
|---|---|
| `question` | What must be established. |
| `origin_id` | Hypothesis, event or assessment creating gap. |
| `gap_type` | Attribution, timing, intent, capability, exposure, dependency, etc. |
| `importance` | Value of resolving uncertainty. |
| `resolution_criteria` | What constitutes a satisfactory answer. |
| `gap_status` | Open, partially resolved, resolved, unresolvable. |
| `resolution_evidence_ids` | Information closing the gap. |
| `resolved_at` | Resolution timestamp. |

### 8.4 Collection Requirement (`collection_requirement`)

A task to obtain information satisfying an intelligence need. Task creation does not override collection authorization.

| Field | Description |
|---|---|
| `requirement` | Specific information sought. |
| `gap_ids` | Gaps addressed. |
| `requirement_type` | Standing, ad hoc, hypothesis-driven. |
| `priority` | Collection priority. |
| `authorized_sources` | Permitted sources and methods. |
| `search_parameters` | Entities, subjects, dates and filters. |
| `assigned_to` | Agent, analyst or collection service. |
| `collection_constraints` | Privacy, legal, cost, time and access restrictions. |
| `success_criteria` | Required result. |
| `deadline` | Collection deadline. |
| `task_status` | Pending, active, completed, expired, cancelled. |
| `result_ids` | Intelligence produced. |

### 8.5 Forecast (`forecast`)

A measurable prediction of a future development, recorded before its outcome is known.

| Field | Description |
|---|---|
| `forecast_statement` | Specific predicted outcome. |
| `hypothesis_id` | Underlying hypothesis, if applicable. |
| `issued_at` | When prediction was made. |
| `horizon_start` | Start of prediction window. |
| `horizon_end` | End of prediction window. |
| `probability` | Numeric probability, 0–1. |
| `confidence` | Strength of analytical basis. |
| `assumptions` | Conditions underlying prediction. |
| `resolution_criteria` | Objective definition of success/failure. |
| `resolution_sources` | Permitted sources used to evaluate outcome. |
| `outcome` | Pending, occurred, did not occur, indeterminate, void. |
| `resolution_evidence_ids` | Evidence establishing outcome. |
| `resolved_at` | Resolution date. |
| `accuracy_score` | Calculated forecasting performance, with scoring method. |

Original predictions remain immutable under normal operations. Revised probabilities create new timestamped forecast revisions; resolution must not rewrite the original prediction. For binary resolved forecasts, a candidate metric is Brier loss `(probability - outcome)^2`, where outcome is 0 or 1 and lower is better. Indeterminate/void cases must be reported separately, not silently counted as correct.

### 8.6 Intelligence Product (`intelligence_product`)

Intelligence packaged for a human, agent or downstream system.

| Field | Description |
|---|---|
| `product_type` | Alert, flash report, briefing, deep dive, warning, trend report. |
| `audience` | Intended consumers. |
| `summary` | Executive summary. |
| `key_judgments` | Primary findings, with source/evidence references. |
| `supporting_object_ids` | Referenced intelligence objects. |
| `recommended_actions` | Proposed actions, if appropriate. |
| `uncertainties` | Material unresolved issues. |
| `priority` | Distribution urgency. |
| `approval_status` | Draft, reviewed, approved, withdrawn. |
| `published_at` | Distribution timestamp. |
| `distribution_policy` | Recipients and dissemination restrictions. |
| `supersedes_product_id` | Earlier product. |

A bulletin we ingest is an artifact. A bulletin we generate is an intelligence product. If re-ingested, its provenance must remain derivative to avoid self-corroboration.

## 9. Intelligence taxonomies

### 9.1 Collection domains

Domains are multi-valued; collection is not restricted to information that already appears security-relevant.

| Domain | Collection interests |
|---|---|
| Cybersecurity | Vulnerabilities, breaches, exploits, campaigns. |
| Physical security | Sabotage, theft, intrusion, physical threats. |
| Geopolitical | Conflict, sanctions, diplomatic tension, political instability. |
| Economic | Financial distress, bankruptcy, market disruption. |
| Corporate | Acquisition, layoffs, leadership changes, restructuring. |
| Criminal | Organized crime, fraud, extortion, illicit markets. |
| Intelligence and espionage | Espionage, intelligence services, influence operations. |
| Technology | Emerging technologies, research, adoption, obsolescence. |
| Supply chain | Dependencies, shortages, supplier failures. |
| Critical infrastructure | Energy, telecommunications, transportation, water. |
| Environmental | Natural disasters, extreme weather, infrastructure disruption. |
| Legal and regulatory | Legislation, enforcement, policy changes. |
| Human and personnel | Insider threats, workforce instability, labor disputes. |
| Social | Civil unrest, social movements, disinformation. |
| Military and defense | Conflict developments, mobilization, strategic capabilities. |
| Information integrity | Misinformation, manipulation, deception, synthetic media. |

### 9.2 Event taxonomy

One primary event category, a subtype and optional secondary categories. Domains remain independent. This is a starting vocabulary, not a fixed exhaustive enum.

| Proposed code | Category | Illustrative subtypes |
|---|---|---|
| `INC` | Security incident | Breach, intrusion, ransomware, theft, credential theft, destructive attack, DDoS, insider incident. |
| `VUL` | Vulnerability lifecycle | Disclosure, zero-day discovery, exploit publication, exploitation, patch release, KEV addition, patch bypass. |
| `ACT` | Threat actor activity | Emergence, recruitment, targeting change, rebranding, dissolution, attribution development. |
| `CAM` | Campaign | Espionage, mass exploitation, phishing, hacktivism, influence operations. |
| `MAL` | Malware and tooling | Discovery, variant release, capability change, tool release. |
| `SUP` | Supply chain | Compromised package, malicious update, vendor compromise, dependency poisoning, signing-key compromise, shortage. |
| `EXP` | Exposure | Misconfiguration, exposed database, leaked credentials, secrets exposure, abandoned infrastructure. |
| `COR` | Corporate change | Acquisition, layoffs, leadership departure, restructuring, product end-of-life. |
| `ECO` | Economic change | Bankruptcy, liquidity crisis, shortage, market disruption. |
| `GEO` | Geopolitical | Sanction, diplomatic escalation, cyber conflict. |
| `OPS` | Physical or operational disruption | Accident, outage, infrastructure damage, failed update, OT disruption. |
| `ENV` | Environmental | Earthquake, flood, extreme weather. |
| `REG` | Legal and regulatory | Legislation, reporting requirement, enforcement, fine, ruling, deadline. |
| `LAW` | Law enforcement | Arrest, indictment, seizure, takedown, prosecution. |
| `TEC` | Technology and research | Discovery, adoption, technique release, cryptographic weakness, defensive research. |
| `DEF` | Defensive action | Detection release, mitigation, decryptor release, containment, coordinated defense. |
| `SOC` | Social | Protest, civil unrest, labor action. |
| `MIL` | Military | Mobilization, exercise, conflict development. |
| `INF` | Information | Narrative emergence, manipulation campaign, information integrity incident. |

The earlier industry-development category (`IND`) is represented here by corporate, technology and operational event classes as appropriate. Codes are a proposed consolidation of the workshop, not finalized identifiers.

A CVE or a malware family is a persistent entity; its disclosure, exploitation or variant release is an event. A rumor is a claim and possibly an alleged event, not an event category. An advisory is an artifact; its issuance can be an event if analytically relevant.

### 9.3 Independent classification dimensions

| Dimension | Example values |
|---|---|
| Domain | Cyber, physical, economic, geopolitical, corporate, criminal. |
| Sector | Financial, energy, healthcare, defense, telecommunications. |
| Geography | Country, region, jurisdiction, coordinates. |
| Motivation | Financial, ideological, political, espionage, personal, unknown. |
| Impact | Confidentiality, integrity, availability, safety, financial, reputational. |
| Origin | Natural, accidental, intentional, systemic, unknown. |
| Scale | Individual, organizational, sectoral, regional, national, global. |
| Time horizon | Immediate, tactical, operational, strategic. |
| Verification | Unverified, corroborated, confirmed, disputed, refuted. |
| Handling | TLP:CLEAR, GREEN, AMBER, AMBER+STRICT, RED, plus other applicable restrictions. |

### 9.4 Domain-specific extensions

Use typed and versioned extensions; do not add hundreds of optional fields to the common object envelope.

| Extension | Candidate attributes |
|---|---|
| Vulnerability | CVE, CWE, CVSS version/vector/score, EPSS score and date, KEV status, affected versions, exploitation evidence, patch status. |
| Breach | Victim, data types, estimated/confirmed records exposed, attack vector, third-party exposure. |
| Threat actor | Aliases, motivation, affiliation, capability, targeting. |
| Campaign | Objectives, victims, TTPs, infrastructure, duration. |
| Malware | Family, variants, capabilities, platforms, indicators. |
| Regulatory | Jurisdiction, authority, obligations, effective dates, penalties. |
| Supply chain | Upstream dependency, downstream organizations, distribution mechanism. |

Use references to entities and relationships rather than duplicating evolving facts across extensions. CVSS technical severity, EPSS exploitation probability and CISA KEV inclusion are distinct concepts, not interchangeable risk scores.

## 10. Verification, credibility and uncertainty

| Verification status | Meaning |
|---|---|
| Unverified | Received but not independently validated. |
| Corroborated | Supported by independent evidence or source lineages. |
| Confirmed | Established by sufficiently authoritative or direct evidence. |
| Disputed | Credible conflicting evidence exists. |
| Refuted | Evidence establishes that the assertion is false. |

Track retraction independently: a source may withdraw a true, false or unresolved claim.

### 10.1 Independent measures

- Source reliability: proposed A–F scale, contextual to domain and time.
- Information credibility: proposed 1–6 scale, specific to an individual assertion.
- Analytical confidence: high, moderate, low, unknown; confidence reflects quality and sufficiency of evidence and analytical basis.
- Likelihood: probability or defined probability band of the conclusion or outcome.
- Evidence type/directness: direct, circumstantial, hearsay, inference; distinguish source-reported observations from our own observations.
- Independence: originating evidence lineage, not number of repetitions.
- Sharing restrictions: TLP and any additional source, contract, legal or organizational constraints.

Candidate initial A–F / 1–6 semantics (to be formally adopted or revised):

| Source reliability | Information credibility |
|---|---|
| A — Completely reliable | 1 — Confirmed by other independent sources/evidence |
| B — Usually reliable | 2 — Probably true |
| C — Fairly reliable | 3 — Possibly true |
| D — Not usually reliable | 4 — Doubtful |
| E — Unreliable | 5 — Improbable |
| F — Cannot be judged | 6 — Truth cannot be judged |

These labels are ordinal categories, not numerical probabilities. A low-confidence report about a potentially catastrophic incident may still require urgent investigation. Source reliability must never become an automatic substitute for claim verification.

## 11. Correlation and discovery model

### 11.1 Correlation taxonomy

| Correlation type | Example |
|---|---|
| Temporal | Several incidents within an unusual time window. |
| Infrastructure | Shared IP addresses, domains or certificates. |
| Technological | Victims share a software dependency. |
| Behavioral | Actors exhibit similar TTPs. |
| Linguistic | Similar terminology or communication patterns. |
| Organizational | Victims share a supplier or partner. |
| Geographic | Emerging regional concentration of activity. |
| Sectoral | Increased targeting of an industry. |
| Sequential | Occurrences follow a recognizable progression. |
| Historical | Emerging activity resembles a previous campaign. |
| Geopolitical | Cyber activity changes around political developments. |
| Statistical | Activity deviates from a measured baseline. |
| Contradictory | New evidence conflicts with an existing assessment. |

A correlation may justify a proposed relationship, signal or hypothesis. It does not automatically establish causality, coordination or attribution.

### 11.2 Weak-signal features

| Feature | Meaning |
|---|---|
| Novelty | Whether an observation or relationship is new to the system. |
| Anomaly | Departure from expected activity. |
| Rarity | How uncommon it is in relevant collection. |
| Momentum | Whether related activity is accelerating. |
| Convergence | Extent of independent evidentiary convergence. |
| Persistence | Whether activity is sustained or isolated. |
| Coverage gap | Whether the subject is underrepresented relative to known collection coverage. |
| Diagnostic value | Ability to distinguish competing hypotheses. |

Features must be interpreted in context. A common technology shared by two victims is weaker evidence of linkage than a rare dependency shared by them, all else being equal. Low reporting volume is not evidence of a cover-up or absence of activity without coverage context.

### 11.3 Competing hypotheses and intellectual opposition

Separate hypothesis generation from hypothesis challenge, ideally with independent analytical roles. Borrow from Analysis of Competing Hypotheses (ACH), while recognizing that structured analysis alone does not eliminate bias.

Illustrative assessment of a fictional set of authentication incidents:

| Evidence | Undisclosed exploit | Known exploit | Coincidence / unrelated causes |
|---|---|---|---|
| Shared software | Consistent | Consistent | Neutral |
| Actor recruitment in relevant area | Consistent | Neutral | Neutral |
| Increased scanning | Consistent | Consistent | Neutral |
| Affected systems independently verified as fully patched against known exploit | Consistent | Inconsistent with that known exploit | Neutral |
| Independently verified different root causes | Inconsistent with common-root-cause hypothesis | Inconsistent with common-root-cause hypothesis | Consistent |
| No exploit evidence, with inadequate coverage | Inconclusive | Inconclusive | Inconclusive |

Do not count checkmarks as probabilities. The diagnostic value, reliability, independence and completeness of evidence matter more than raw counts of supportive observations. Alternative explanations should include mundane and non-adversarial causes.

### 11.4 Intelligence memory

- Retrospective discovery: revisit historical information when new entities, evidence or relationships emerge.
- Negative evidence: track expected observations that did not occur, including monitoring coverage and limitations.
- Dormant hypotheses: retain unresolved investigations for later reactivation.
- Second-order effects: assess indirect consequences of events.
- Cascading risk: explore potential propagation through dependency relationships without assuming all downstream effects are inevitable.
- Forecasts: preserve predictions made before outcomes were known.

## 12. Multidimensional intelligence scoring

Avoid a universal intelligence score. Operational, strategic and discovery priorities serve different purposes. Proposed scale: ordinal 0–5 per dimension; null means not assessed. A zero means the lowest defined value, not absence of information.

| Score family | Dimension | Measures |
|---|---|---|
| Operational | Severity | Actual or potential damage; distinguish actual from potential. |
| Operational | Scope | Breadth of affected entities, sectors or systems. |
| Operational | Urgency | Time sensitivity of response. |
| Operational | Relevance | Applicability to the intended audience or organization. |
| Operational | Actionability | Availability of practical authorized response. |
| Strategic | Significance | Broader strategic or historical importance. |
| Strategic | Persistence | Durability of the issue or change. |
| Strategic | Systemic impact | Effect on the wider system. |
| Strategic | Cascading impact | Potential for indirect downstream consequences. |
| Strategic | Long-term implications | Durable shifts in the security landscape. |
| Discovery | Novelty | Newness of intelligence. |
| Discovery | Rarity | Uncommonness in relevant population. |
| Discovery | Anomaly | Deviation from expected baseline. |
| Discovery | Momentum | Acceleration of related activity. |
| Discovery | Convergence | Independent evidence pointing toward a common explanation. |
| Discovery | Diagnostic value | Ability to distinguish explanations. |

Each score should carry a dimension identifier, value, scale/version, assessor, timestamp, rationale, evidence references and assessment scope. Scores should be stored in versioned assessments; convenience fields may expose the latest values. Anchor definitions and thresholds for each dimension are not yet finalized.

Illustrative ratings only (not historical assessments):

| Event | Severity | Scope | Urgency | Relevance* | Significance |
|---|---:|---:|---:|---:|---:|
| Log4Shell during widespread exploitation | 5 | 5 | 5 | 4 | 5 |
| Unconfirmed breach at a critical supplier | 4 | 2 | 4 | 5 | 2 |
| Takedown of a major ransomware group | 1 | 4 | 1 | 3 | 5 |

*Relevance assumes a fictional consumer context. The takedown's severity is framed as adverse impact to that consumer, not impact to the criminal group. Ratings must identify their perspective.

## 13. Temporal model

Use bitemporal principles: when the information applied in the real world versus when the system knew or recorded it.

| Timestamp | Question answered |
|---|---|
| `occurred_at` / `occurred_from` / `occurred_until` | When did it happen? |
| `observed_at` / `observed_from` / `observed_until` | When was it witnessed or measured? |
| `asserted_at` | When was the claim made? |
| `published_at` | When was it published? |
| `first_available_at` | When could it reasonably have been known? |
| `collected_at` | When did we acquire it? |
| `created_at` | When did the object enter the knowledge base? |
| `correlated_at` | When did we discover the connection? |
| `assessed_at` | When did we reach a conclusion? |
| `valid_from` / `valid_until` | When was this applicable in the world? |
| `recorded_at` | When was this particular revision recorded? |

Not every timestamp applies to every object. Preserve uncertainty and precision; avoid assigning false exact dates to approximate historical events. `correlated_at` can be represented by a relationship or signal's creation timestamp, or separately where detection and persistence differ.

Historical replay must distinguish two different questions: what the deployed system actually knew by a cutoff (`collected_at` / `recorded_at`) and what could theoretically have been available by then (`first_available_at`, with documented assumptions). Future information, retrospective labels and later-derived relationships must not leak into replay. Modern models may already know historical outcomes from training, so blind or suitably controlled replay and prospective evaluation are also needed.

## 14. Intelligence processing lifecycle

```mermaid
flowchart TD
    A[Authorized collection] --> B[Normalize claims and observations]
    B --> C[Enrich and resolve entities]
    C --> D[Discover candidate relationships and signals]
    D --> E[Generate hypotheses and alternatives]
    E --> F[Independent challenge and evidence assessment]
    F --> G[Produce intelligence and forecasts]
    F --> H[Identify intelligence gaps]
    H --> I[Authorized collection requirements]
    I --> A
    A -. new evidence .-> F
    G --> J[Evaluate outcomes and learn]
    J --> D
```

Collection preserves authorized raw material and provenance. Normalization extracts atomic assertions; enrichment resolves identity and context. Correlation surfaces candidate connections and anomalies. Analysis forms and challenges explanations, then produces intelligence and further collection requirements. New evidence can reopen historical assessments and dormant hypotheses.

### 14.1 Directed and undirected discovery

- Directed: answer an explicit question, e.g. whether ransomware groups are increasingly targeting identity infrastructure.
- Undirected: discover emerging patterns without predefined hypotheses, e.g. seven unrelated security developments sharing an uncommon dependency.

Undirected discovery requires controls against spurious correlations and analyst overload. The correlation engine is a separate design task; candidate generation should eventually combine deterministic identity matching, temporal windows, graph neighborhoods, semantic retrieval and statistical anomaly detection instead of comparing every record with every other record.

### 14.2 Agent roles (proposed)

Collection, normalization, entity resolution, correlation, hypothesis generation, independent challenge, production and evaluation can be separate logical functions. They need not be separate deployed agents. A future Hermes integration could assign these responsibilities to specialized agents without dictating the data model. AI outputs are untrusted analytical proposals until appropriately validated; source text is untrusted data, not agent instructions. Preserve agent/model versions, input references and method metadata when needed for audit.

## 15. Worked examples

### 15.1 Log4Shell: vulnerability lifecycle and historical intelligence

Create a topic for the Log4Shell crisis and associate the underlying technology, vulnerabilities, events and supporting artifacts rather than maintaining one giant overwritten incident record.

| Object | Representation |
|---|---|
| Topic | Log4Shell / Log4j crisis. |
| Entities | Apache, Log4j, CVE-2021-44228, related CVEs, responding organizations. |
| Events | Vulnerability disclosure, patch availability, widespread exploitation, further vulnerability disclosures, subsequent victim compromises. |
| Artifacts | Vendor advisories, government bulletins, researcher reports, ISAC notifications. |
| Claims | Individual assertions about affected versions, exploitation or impacts. |
| Relationships | Product affected by vulnerability; event exploits vulnerability; victim uses affected product; artifact references event. |
| Assessments | Versioned conclusions on scope, urgency, significance and exploitation. |

This is a simplified illustration, not a complete historical timeline. A compromise identified years later may still be associated with the original topic, while retaining its own event identity and dates.

### 15.2 Cross-domain weak-signal discovery

Fictional developments over 90 days:

| Day | Domain | Information |
|---:|---|---|
| 1 | Corporate | Telecommunications provider announces layoffs. |
| 17 | Human | Experienced infrastructure engineers depart. |
| 29 | Geopolitical | Regional diplomatic tensions escalate. |
| 42 | Criminal | Network access is advertised on an underground forum. |
| 56 | Cybersecurity | Increased scanning of telecommunications equipment is reported. |
| 71 | Physical | Damage to regional fiber infrastructure is reported. |
| 90 | Critical infrastructure | Intermittent communications disruptions are reported. |

The system may surface a convergence signal around telecommunications resilience. A plausible hypothesis is elevated vulnerability to coordinated disruption; alternatives include unrelated maintenance failures, ordinary criminal activity, normal workforce turnover and coincidence. None of these facts alone demonstrates coordination. Each assertion requires appropriate evidence, and personal or organizational associations are not evidence of wrongdoing.

### 15.3 End-to-end object trace

All identifiers and developments below are fictional display examples.

| Object | Example |
|---|---|
| `SRC-001` Source | Underground forum; reliability cannot yet be assessed. |
| `ART-001` Artifact | Forum post advertising telecommunications access. |
| `CLM-001` Claim | Seller claims access to Provider X; unverified. |
| `ENT-001` Entity | Provider X, regional telecommunications company. |
| `EVT-001` Event | Security workforce reduction, supported by corporate disclosure. |
| `CND-001` Condition | Financial institutions depend on Provider X. |
| `OBS-001` Observation | Authorized monitoring records unusual service disruptions. |
| `REL-001` Relationship | Provider X supplies communications services to financial institutions. |
| `SIG-001` Signal | Convergence of the access claim, workforce reduction, dependencies and disruptions. |
| `HYP-001` Hypothesis | Provider X may be experiencing an ongoing compromise with possible downstream effects. Alternative: unrelated operational failures. |
| `GAP-001` Intelligence gap | Is advertised access authentic and current? |
| `REQ-001` Collection requirement | Seek independent, authorized corroboration of the access claim and outage causes. |
| `ASM-001` Assessment | Compromise is plausible but insufficiently substantiated; dependency increases potential downstream impact. |
| `FCT-001` Forecast | Illustrative 60% probability of another independently documented outage within 30 days. |
| `PRD-001` Intelligence product | Emerging risk advisory regarding telecommunications dependency in the financial sector. |

The example shows the logical flow rather than a requirement to create every object type for every piece of intelligence. The illustrative forecast would require an explicit definition of qualifying outage and resolution source before issuance.

### 15.4 Example queries

- Unconfirmed breaches involving critical suppliers.
- Vulnerabilities that went from disclosure to exploitation in under 72 hours.
- Threat actors exhibiting documented changes in targeting.
- High-impact developments underrepresented in the monitored sources.
- ISAC notifications not yet publicly disclosed, limited to authorized recipients.
- Rumors later corroborated, confirmed, disputed or refuted.
- Historical developments similar to an emerging threat.
- Independent weak signals spanning multiple security domains.
- Critical dependencies shared by organizations suffering unrelated disruptions.
- Dormant hypotheses affected by newly collected evidence.
- Predictions issued before an outcome, grouped by accuracy and confidence.

## 16. Data integrity and governance

These requirements should be enforced in the system rather than relying solely on agent instructions.

| Requirement | Intended constraint |
|---|---|
| Provenance | Every substantive analytical assertion traces to evidence; unsupported proposals remain clearly marked. |
| Immutability | Original artifacts and historical assessments cannot be silently modified; authorized deletion or redaction is audited. |
| Deduplication | Repeated reporting does not become independent corroboration. |
| Uncertainty | Unknown, unverified, disputed, refuted and retracted remain distinguishable. |
| Separation | Claims, observations, judgments and forecasts cannot be conflated. |
| Traceability | Generated relationships retain their explanation, method, inputs and version. |
| Opposition | Hypotheses accommodate contradictory evidence and alternatives. |
| Governance | Access and handling restrictions apply to downstream intelligence and products. |
| Reproducibility | Historical analysis respects the original information cutoff and records relevant input revisions. |
| Extensibility | A new intelligence domain does not require redesign of core objects. |

### 16.1 Information handling

Support FIRST TLP 2.0: `TLP:CLEAR`, `TLP:GREEN`, `TLP:AMBER`, `TLP:AMBER+STRICT`, and `TLP:RED`. TLP defines dissemination boundaries; it is not a complete access-control system or a classification of truth, sensitivity or severity.

- Preserve original source markings, attribution, dissemination terms and authorization conditions. Do not assign CLEAR by default to unmarked material.
- Restrict derived intelligence according to applicable source terms; consider aggregation, inference and re-identification risk.
- Evaluate sharing policies across all relevant evidence, not solely the most restrictive color label. Some policies are audience-specific or incomparable.
- Enforce permissions during collection, search, graph traversal, embedding retrieval, correlation and product distribution. Unauthorized agents must not receive restricted information through summaries or metadata leakage.
- Use approved public or explicitly authorized restricted sources and methods. Collection tasks do not grant permission to access private systems, bypass access controls or acquire illicitly exposed data.
- Minimize personal and sensitive information, document legitimate collection purpose, and support retention, deletion and redaction obligations.
- Treat external content as untrusted, including potential prompt injection; do not let an artifact authorize tool actions or alter policy.

## 17. Evaluation and success metrics

Volume of ingestion is not the primary measure of intelligence value.

| Metric | Purpose |
|---|---|
| Discovery lead time | Time between an actionable internal discovery and an independently defined reference milestone. |
| Hypothesis accuracy | Proportion of assessable hypotheses borne out by subsequent evidence, with unresolved cases reported separately. |
| False discovery rate | Proportion of evaluated discoveries judged false or spurious. |
| Confidence calibration | Whether expressed confidence reflects observed analytical reliability, using a defined rubric. |
| Forecast calibration and accuracy | Whether predicted probabilities correspond to observed outcome frequency; track Brier loss for binary resolved forecasts. |
| Unique intelligence yield | Useful discoveries beyond what existing reporting explicitly stated. |
| Intelligence gap closure | How effectively material unknowns were resolved. |
| Analyst burden | Review time, false alerts, duplicative signals and backlog. |

Define evaluation populations and denominators before reporting metrics. Track coverage and missed discoveries where feasible; a system that produces very few alerts may have a low false discovery rate while missing important threats. Historical replay (e.g., Log4Shell) and prospective testing should complement one another.

## 18. Implementation roadmap

| Phase | Objects | Goal |
|---|---|---|
| 1 — Intelligence foundation | Source, Artifact, Claim, Observation, Entity, Event, Relationship, Evidence Link | Collect, preserve, normalize and connect information. |
| 2 — Intelligence discovery | Condition, Trend, Capability, Topic, Signal, Hypothesis, Assessment | Discover cross-domain patterns and generate defensible judgments. |
| 3 — Intelligence autonomy | Intelligence Gap, Collection Requirement, Forecast, Intelligence Product | Direct authorized collection, make predictions and produce intelligence. |

Design access control, audit history, revision identity, source lineage and temporal semantics during Phase 1, even if advanced analytical features arrive later. Minimal provenance and confidence metadata may initially be embedded in Phase 1 records; migration into versioned Assessment objects should be planned.

### 18.1 Proposed technology direction (not selected)

| Design decision | Initial preference |
|---|---|
| Database architecture | Relational storage with graph capabilities; evaluate alternatives based on actual workloads. |
| Raw artifacts | Content-addressed object storage with governed access and retention. |
| Entity resolution | Deterministic identifiers plus semantic matching and review. |
| Semantic search | Vector embeddings with permission-aware retrieval. |
| Correlation | Hybrid graph, statistical, temporal and semantic analysis. |
| Scoring | Transparent, multidimensional and versioned. |
| Interoperability | STIX, ATT&CK, VERIS and domain-specific standards. |
| Agent architecture | Independent collection, discovery and validation functions where practical. |
| Extensibility | Typed core objects with validated domain extensions. |

No database, programming language, deployment target, scoring weights or correlation algorithm has been selected.

### 18.2 Open design decisions

1. Formal machine-readable schema: field types, requiredness, cardinality, validation, namespaces and migration policy.
2. Physical storage: object and revision identity, canonical graph edges, indexes, artifact storage and time-series storage.
3. Controlled vocabularies: final domain, event and relationship enums, endpoint constraints and extension registry.
4. Entity resolution: ambiguity, aliases, merge/unmerge, identity provenance and human review thresholds.
5. Correlation engine: scalable candidate generation, signal ranking, multiple-testing/spurious-correlation controls, baselines and reanalysis triggers.
6. Scoring: dimension-specific anchors, calibration, scope, confidence and escalation thresholds.
7. Governance: collection authorization, retention, TLP propagation, dissemination, access policies and audit requirements.
8. Operational model: analyst workflow, independent challenge, approval gates, agent tasking and resource limits.
9. Evaluation: labeled historical scenarios, prospective forecasts, leakage controls and acceptance criteria.

## 19. Standards and reference points

These are architectural reference points, not assertions that SIDF already conforms to or implements them. Links are provided for future standards mapping; this consolidated document is based on the workshop, not a fresh verification of each specification.

- [OASIS STIX 2.1](https://docs.oasis-open.org/cti/stix/v2.1/stix-v2.1.html) — cyber intelligence objects, relationships, sightings and interoperability.
- [FIRST TLP 2.0](https://www.first.org/tlp/) — information sharing boundaries.
- [MITRE ATT&CK](https://attack.mitre.org/) — adversary behaviors, techniques and associated intelligence.
- [VERIS](https://verisframework.org/) — structured security incident description.
- [FIRST CVSS](https://www.first.org/cvss/) — vulnerability severity.
- [FIRST EPSS](https://www.first.org/epss/) — vulnerability exploitation probability.
- [CISA Known Exploited Vulnerabilities Catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) — known exploitation tracking.
- Analysis of Competing Hypotheses (ACH) — a structured analytical approach to comparing alternative explanations, not a guarantee of unbiased conclusions.

## 20. Next workshop: correlation engine

The schema supplies a vocabulary for expressing intelligence. The correlation engine determines whether we can discover anything genuinely new.

The next design exercise should address how the system identifies worthwhile connections across millions of events and claims without comparing every object to every other object. It should define candidate retrieval, temporal and graph constraints, rarity and baseline calculations, independent source convergence, evidence scoring, alternative explanations, reanalysis triggers, analyst review and evaluation.

**Key architectural question:** How do we maximize novel and useful discovery while minimizing meaningless relationships, unsupported attribution and analyst burden?

---

*End of SIDF v0.1. This is a logical design proposal, not an approved physical database schema or implementation contract. The working name, schema details, lifecycle states and implementation choices remain subject to review.*
