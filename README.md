# voice-ai-agent-skills

[![CI](https://github.com/saizul/voice-ai-agent-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/voice-ai-agent-skills/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/voice-ai-agent-skills?sort=semver)](https://github.com/saizul/voice-ai-agent-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/saizul/voice-ai-agent-skills?style=social)](https://github.com/saizul/voice-ai-agent-skills/stargazers)

**Agent Skills that help Claude Code and Codex build voice AI receptionists that disclose they are AI, escalate emergencies, collect clean data and never create duplicate records.**

Three skills for the parts of a voice agent project that break in production: the system prompt (disclosure, safety, handoff, promises), the structured intake record that goes to the CRM, and the webhook pipeline that receives the same event twice. Each skill ships a standard-library-only Python script.

- **Deterministic checks.** Each skill ships a standard-library-only Python script that reads
  files you export and reports findings as text or JSON, with CI-friendly exit codes.
- **Safe by default.** Scripts are read-only and offline. They never call an API, change a
  live system or print secret values.
- **Tested.** Every script has unit tests, run on Python 3.11-3.13 in CI, plus a validator for
  the skill format and the plugin manifests.

## Skills

| Skill | What it does | Try asking |
| --- | --- | --- |
| [voice-agent-prompt-review](skills/voice-agent-prompt-review/SKILL.md) | Lints receptionist prompts for AI disclosure, emergency path, human handoff, read-back, brevity, recording notice, over-promising and pasted keys | "Review my Vapi prompt for a plumbing company" |
| [call-intake-validator](skills/call-intake-validator/SKILL.md) | Validates intake JSON/JSONL: required fields, E.164 phones, emails, postal codes, future ISO dates, enums, IANA time zones, escalation logic | "Check the records my voice agent sent to HubSpot" |
| [webhook-reliability-check](skills/webhook-reliability-check/SKILL.md) | Audits event logs for duplicate IDs, replays and double processing; plans bounded backoff with jitter and classifies HTTP codes | "Why do customers get two confirmation emails?" |

## Install

### Claude Code: plugin marketplace (recommended)

```text
/plugin marketplace add saizul/voice-ai-agent-skills
/plugin install voice-ai-agent-skills@voice-ai-agent-skills
```

Plugin skills are namespaced, e.g. `/voice-ai-agent-skills:voice-agent-prompt-review`. Claude also picks them up when your
request matches a skill's description.

### Claude Code: copy the skills

```bash
git clone https://github.com/saizul/voice-ai-agent-skills.git
mkdir -p ~/.claude/skills && cp -r voice-ai-agent-skills/skills/* ~/.claude/skills/
```

Each release has one zip per skill and an all-skills zip under
[Releases](https://github.com/saizul/voice-ai-agent-skills/releases).

### Codex CLI

```bash
git clone https://github.com/saizul/voice-ai-agent-skills.git
mkdir -p ~/.agents/skills && cp -r voice-ai-agent-skills/skills/* ~/.agents/skills/
```

[AGENTS.md](AGENTS.md) explains how Codex and other agents should use these skills.

### Any other agent

The skills follow the open [Agent Skills format](https://agentskills.io/specification): a
folder with `SKILL.md`, `scripts/` and `references/`. Every script also works on its own
with `--help`.

## How skills work

At startup the agent loads only each skill's `name` and `description`. When a request
matches, it reads that `SKILL.md` and follows its workflow; `references/` is read only when
a step points to it. Scripts run as normal commands, so their output is exact and repeatable.

## FAQ

**Does this work with Retell, Vapi or my own Twilio stack?**
Yes. The skills work on files: a prompt, intake JSON and event logs. They do not depend on a provider SDK.

**Do the scripts call any API?**
No. They are offline and read-only.

**Is this legal advice on call recording?**
No. The prompt checklist reminds you to disclose recording; the business must confirm the rules for its location.

## Roadmap

Ideas for new skills and checks (good first contributions):

- `voice-agent-test-calls` - scripted test call scenarios and expected outcomes
- `transcript-redaction` - redact phone numbers, emails and card numbers from transcripts
- `after-hours-routing` - business hours and holiday routing tables
- `voice-latency-budget` - first-response latency budget per pipeline stage
- `sms-follow-up-templates` - compliant follow-up message templates

## Contributing

New checks, fixtures from real setups (redacted) and fixes are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md):

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py && ruff check . && ruff format --check . && pytest
```

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report security issues privately
as described in [SECURITY.md](SECURITY.md). Retell, Vapi, Twilio and other names are trademarks of their owners; this project is independent.

## License

[MIT](LICENSE) (c) Saizul Amin
