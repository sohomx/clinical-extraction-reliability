# Security

This repository contains synthetic data only. Never add real patient data,
PHI, credentials, or API keys to issues, pull requests, or commits.

The LLM adapter reads no API keys and makes no network calls by default; any
provider integration must inject its own capped, pinned adapter outside this
repository's defaults.

To report a security issue, contact the maintainer privately rather than
opening a public issue with sensitive detail.
