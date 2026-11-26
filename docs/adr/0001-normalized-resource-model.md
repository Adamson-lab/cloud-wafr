# ADR-0001 Normalized resource model
**Status:** accepted. **Decision:** collectors translate each cloud into nine normalized resource types, and
controls are written once against that model. **Why:** three native check sets would triple catalog maintenance
and make scores incomparable across clouds. **Trade-off:** normalization loses cloud-specific nuance; the
catalog therefore targets architecture-level controls, not exhaustive misconfiguration coverage.
