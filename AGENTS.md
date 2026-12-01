# AGENTS.md

Guidance for Codex CLI and other coding agents that use or work on this repository.

## Using the skills

The skills live in `skills/<name>/SKILL.md` and follow the Agent Skills format.

1. Pick the skill whose `description` matches the user's request:

   | Request is about | Skill |
   | --- | --- |
   | voice agent system prompts, receptionist scripts, agent over-promising | `voice-agent-prompt-review` |
   | structured intake records, extraction quality, intake schema | `call-intake-validator` |
   | duplicate webhooks, idempotency, retries, dead-letter queues | `webhook-reliability-check` |

2. Read that `SKILL.md` completely and follow its Workflow section in order.
3. Paths such as `scripts/x.py` and `references/y.md` are relative to the skill folder.
   `${CLAUDE_SKILL_DIR}` in the text means that folder.

## Safety rules (apply to every skill)

- Scripts are offline and read-only. Never place real calls, send SMS or write to a CRM yourself; show the command or change and let the user run it.
- Never print API keys, tokens or full customer records. Quote the field and value only when needed.
- Emergency handling must send callers to emergency services and a human, never give repair instructions.
- Do not claim a booking is confirmed or that the system guarantees exactly-once delivery.

## Working on this repository

```bash
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

- Scripts: Python 3.8+ standard library only, `#!/usr/bin/env python3`, `argparse` with
  `--help`, `--json` for structured output, exit 0/1/2 (ok / findings / error).
- Every script needs tests in `tests/`. Use `example.com`, documentation IP ranges and
  obviously fake values in fixtures.
