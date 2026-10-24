# Incident RCA Template

````markdown
# Incident Review: <short title>

| Field | Value |
|---|---|
| Incident ID | INC-<YYYYMMDD>-<slug> |
| Status | Draft — blameless review pending · Version 0.1 |
| Severity | SEV-1 / 2 / 3 (definition) / TBD (Q-xx) |
| Date / duration | <start → end, UTC> · impact duration <…> |
| Systems | COMP-xx, release <version>, environment |
| Authors / reviewers | <roles> |
| Detail level | brief / standard / full |

## 1. Summary
3–5 plain-language sentences: what happened, who was affected, how it was fixed, and the main lesson.

## 2. Impact
| Dimension | Value | How counted / source |
|---|---|---|
| Users / requests affected | 14 genuine enquiries rejected | Relay log 401 count, 09:12–18:40 UTC |
| Data lost / incorrect | … | … |
| Money / SLA | TBD (Q-xx) | |

## 3. Timeline (UTC)
| ID | Time | Event | Source |
|---|---|---|---|
| T-01 | 2026-10-21 09:05 | Release v1.1.0 merged; auto-deploy | `git log`, Vercel deploy log |
| T-02 | … | **Impact starts** … | relay log line 3 |
| T-0n | … | **Detected** by … | chat 16:52 |

**Time to detect:** … · **Time to mitigate:** … · **Time to resolve:** …

## 4. Detection and Response
How it was detected, and why it wasn't detected sooner. What responders did at each decision point. What helped and what slowed them down.

## 5. Root Cause Analysis
### 5.1 Causal chain
1. Trigger … — **Confirmed** (evidence)
2. … — **Confirmed** (evidence)
3. … — **Hypothesis H-01** (how to confirm or reject)

**Root cause:** … (Confirmed) / Unknown — leading hypotheses H-01, H-02.

### 5.2 Contributing factors
| ID | Factor | Type (technical / process / organisational / environmental) | Evidence |
|---|---|---|---|

### 5.3 Hypotheses
| ID | Hypothesis | Evidence for / against | How to confirm | Status (Open / Confirmed / Rejected) |
|---|---|---|---|---|

## 6. Lifecycle Gaps (where the SDLC let it through)
| Stage | Gap | Specific artifact | Action |
|---|---|---|---|
| Tests | No case for the relay secret mismatch | AC-01.1 / TC set | AI-01 |
| Runbook | CHK-07 was manual and skipped | RUNBOOK-v1.1.0 CHK-07 | AI-02 |
| Monitoring | No alert on relay 401 | SDD §8 / NFR-xx | AI-03 |

## 7. What Went Well / Poorly / Lucky
- **Well:** …
- **Poorly:** …
- **Lucky:** things that limited impact by chance, which shouldn't be relied on.

## 8. Action Items
| ID | Action (specific, checkable) | Type | Priority | Owner (role) | Due | Changes artifact | Issue |
|---|---|---|---|---|---|---|---|
| AI-01 | Add TC: relay secret mismatch is detected before go-live | Detect | P1 | QA | <date> | TEST-CASES (AC-01.1) | — |

## 9. Assumptions
| ID | Assumption | Impact if wrong |
|---|---|---|

## 10. Open Questions
| ID | Question | Ask (role) | Affects |
|---|---|---|---|
````
