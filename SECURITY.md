# Security Policy

## Supported versions

Security fixes are applied to the latest released version. This project is
currently pre-1.0, so users should review changes before upgrading.

## Reporting a vulnerability

Please report suspected vulnerabilities privately through GitHub's security
advisory feature for this repository. Include a minimal reproduction, affected
version, impact, and any suggested mitigation. Do not include real credentials
or sensitive response data in the report.

If private vulnerability reporting is unavailable, use the
[SharifGPT support page](https://sharifgpt.com/support/) and identify the
message as a security report. Do not open a public issue with exploit details.

## Security model

The CLI performs local file reads and optional report writes. It makes no
network requests and executes no code from response text. Case-suite authors can
provide regular expressions, and Python's regular-expression engine does not
provide a portable timeout. A malicious or pathological pattern can therefore
consume excessive CPU time. Only run suites from sources you trust, and inspect
new regular expressions during review.

Input files larger than 10 MiB are rejected to reduce accidental resource use.
This is a convenience boundary, not a hardened sandbox. Do not use the tool to
process secrets unless the surrounding machine and report destination are
appropriately protected.
