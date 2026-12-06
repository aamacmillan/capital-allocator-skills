# Security policy

## Reporting a vulnerability

Please do not open a public issue for security problems. Use GitHub's private vulnerability reporting for this repository ("Security" tab, "Report a vulnerability"). If that is unavailable, contact the maintainer through the contact details on the maintainer's GitHub profile.

Include what you found, how to reproduce it, and its impact. We aim to acknowledge reports within 7 days.

## Scope

- Scripts in `scripts/` and `tools/`: for example unsafe file handling or code execution from input files.
- Secrets or personal data committed by mistake.
- Skill instructions that could lead an agent to take harmful actions (sending, paying, signing, trading) without human approval.

## What we do

- Secret scanning with gitleaks in CI and in the pre-commit configuration.
- Scripts read only the input files given on the command line and write to standard output.
- The installer writes only inside the target folder it is given.

## Supported versions

Only the latest release receives fixes.
