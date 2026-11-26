# Security
* Collectors must use read-only roles and workload identity federation; never commit credentials.
* `wafr serve` has no authentication: keep it on localhost or behind an authenticating proxy.
* Report vulnerabilities privately to the maintainers via GitHub security advisories.
