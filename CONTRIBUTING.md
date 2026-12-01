# Contributing to voice-ai-agent-skills

Thank you for helping! New checks, new skills, fixes, redacted fixtures and clearer docs are
all welcome. Comment on an issue before you start so nobody else picks the same one.

## Good first issues

1. prompt_lint.py: `--lang` option with Bangla and Spanish keyword lists
2. intake_check.py: E.164 normalisation suggestions for local formats
3. intake_check.py: support `minimum`/`maximum` for numeric fields in the spec
4. event_audit.py: CSV input
5. event_audit.py: report latency between received_at and processed_at
6. New skill: transcript redaction (see roadmap)
7. prompt_lint.py: detect lists or URLs that will be read aloud
8. event_audit.py: `--window` to only count duplicates within N minutes

## Development setup

```bash
git clone https://github.com/saizul/voice-ai-agent-skills.git
cd voice-ai-agent-skills
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

## Write a new skill

1. Copy `templates/skill/` to `skills/<your-skill>/` and rename it in the frontmatter.
2. Write the description with a clear "Use when ..." sentence.
3. Keep `SKILL.md` under 400 lines; move detail to `references/`.
4. Add the skill to `.claude-plugin/marketplace.json` and add tests for its script.

## Quality bar

- Scripts are read-only, offline and standard-library only.
- Findings say what is wrong, where, and how to fix it.
- No real customer data, tokens or IP addresses in fixtures.

## Pull request process

Run the validator, ruff and pytest locally, update `CHANGELOG.md` under *Unreleased*, and
describe what you tested in the PR.
