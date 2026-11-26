# ADR-0004 Standard-library-only core
**Status:** accepted. **Decision:** the engine, reports and HTTP service use only the Python standard library;
cloud SDKs are optional and lazily imported. **Why:** minimal supply-chain surface and easy approval in
restricted environments.
