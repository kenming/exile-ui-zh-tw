# Agent working rules

- Keep the project a minimal overlay of pinned upstream; never commit upstream binaries, local game data, configs, logs, tokens or generated output.
- Preserve upstream license and stable modifier IDs. Separate UI labels, client parsing, risk profiles.
- Use actual zh-TW client samples or paired data; do not invent game strings. Treat unresolved modifiers as unknown.
- Update docs/validation.md with evidence and limits; run Python unit tests and check_build.py before commits.
- No automatic game interaction, no unattended gameplay, no use of private session credentials.
