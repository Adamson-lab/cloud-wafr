# ADR-0002 Unknown is not pass
**Status:** accepted. **Decision:** a missing property yields UNKNOWN, excluded from the score and surfaced as
evidence coverage. **Why:** treating gaps as passes rewards broken collectors; treating them as fails creates noise.
