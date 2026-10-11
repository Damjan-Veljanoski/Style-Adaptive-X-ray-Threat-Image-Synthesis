# CLAUDE.md

All project instructions for agents live in `AGENTS.md`, which is imported below so that every agent tool reads the same rules.

@AGENTS.md

## Claude Code specifics

- The logging rules in `AGENTS.md` ("Keeping the project logs up to date") apply to every Claude Code session. Update `docs/decisions.md`, `docs/limitations.md` and `docs/progress.md` as things happen, and mention each new entry in your reply.
- This is a Windows machine; the user may move training to WSL2. When in WSL2, keep datasets on the Linux file system, not under `/mnt/c`.
