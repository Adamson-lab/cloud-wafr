# Executive brief

## The problem
Well-Architected reviews are valuable but manual. Each cloud uses a different framework and vocabulary, results
are workshop opinions, and findings age out within weeks. Executives cannot compare business units or clouds, and
regulators increasingly ask for *evidence* of resilience, access control and testing, not slide decks.

## What the platform answers

| Role | Question | Where answered |
|---|---|---|
| CISO / CRO | Which critical exposures exist right now, in which cloud? | Top risks, open critical count |
| CIO / CTO | Are tier-0 services zone-redundant and recovery-tested? | Reliability pillar, REL-001/004/006 |
| CFO / FinOps | Where is spend unmanaged or wasted? | Cost pillar, COST-001..004 |
| Risk committee | What risk have we formally accepted, and has it expired? | Waiver register, expired list |
| Audit / regulator | Can you reproduce this result? | Deterministic engine, versioned inputs (diagram 09) |

## Regulatory context (indicative)
Controls carry indicative references to NIST 800-53, PCI DSS 4.0, ISO 27001, DORA and FFIEC themes. These help
GRC teams map findings; they are **not** a statement of compliance with any regime.

## What this is not
Not a CSPM replacement (it assesses architecture posture against framework intent over a normalized resource
model, not every misconfiguration), not an auto-remediation tool, and not a substitute for human architecture
review of design trade-offs. It automates the measurable part so humans can spend time on the judgment part.
