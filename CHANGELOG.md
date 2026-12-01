# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-01

### Added

- `voice-agent-prompt-review`: Lints receptionist prompts for AI disclosure, emergency path, human handoff, read-back, brevity, recording notice, over-promising and pasted keys
- `call-intake-validator`: Validates intake JSON/JSONL: required fields, E.164 phones, emails, postal codes, future ISO dates, enums, IANA time zones, escalation logic
- `webhook-reliability-check`: Audits event logs for duplicate IDs, replays and double processing; plans bounded backoff with jitter and classifies HTTP codes
- Skill validator, plugin manifests, CI and release workflow.

[Unreleased]: https://github.com/saizul/voice-ai-agent-skills/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/saizul/voice-ai-agent-skills/releases/tag/v0.1.0
