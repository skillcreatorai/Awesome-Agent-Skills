---
name: device-handoff
description: Save and resume structured conversation handoffs between cloud/mobile and local/laptop AI coding agent sessions via your own private GitHub repo or Google Drive folder.
---

# Device Handoff (Cloud/Mobile ↔ Local/Laptop)

Carry compact, accurate conversation state across separate AI coding agent environments (cloud/mobile vs. local/laptop) without pasting raw chat transcripts.

> **Important constraint:** Skills cannot read another isolated conversation's private transcript directly. This skill works by reading and writing a structured snapshot in a **shared store** reachable from both devices.

## When to Use This Skill

- Switching from a **mobile or cloud** coding session to a **local laptop** session (or vice versa).
- Handing off work between an **office PC** and a **home laptop**.
- Continuing a task across two different AI coding agents (e.g., Antigravity, Claude Code, Cursor, Codex) working on the same repository.

## What This Skill Does

1. **Backend Selection (Privacy-First):**
   - **GitHub repo (default for code projects):** `.agents/handoff/LATEST.md` and `.agents/handoff/history/YYYY-MM-DD_<device>_<short-slug>.md`.
   - **Google Drive (optional for non-coding chats):** A folder named `AGY-Handoff` containing `LATEST.md` when Google Drive is connected.
   - **Local fallback:** Writes `.agents/handoff/LATEST.md` locally and prints a copy-ready summary block if neither backend is connected.
2. **Strict Secret Hygiene:**
   - Never saves API keys, access tokens, passwords, cookies, session IDs, `.env` values, or private keys.
   - Keeps `LATEST.md` under ~100 lines (decisions, file paths, state, next step — no raw chat dumps).
3. **State Verification on Resume:**
   - Always verifies current files and `git status` before continuing so stale notes are caught immediately.

## How to Use

### Commands
- **`save handoff`** — Inspect current git state, write `.agents/handoff/LATEST.md` and a timestamped history file, stage only `.agents/handoff/`, commit, and push if remote access is available.
- **`resume handoff`** — Pull latest changes (if safe and clean), read `.agents/handoff/LATEST.md`, verify `git status` / referenced files, print a **3-line recap** (`Goal`, `Completed`, `Next Step`), and continue.
- **`handoff status`** — Report the active backend, `LATEST.md` timestamp/source, and recent history files.

## Handoff Template (`LATEST.md`)

```markdown
# Handoff Snapshot
- **Updated:** <YYYY-MM-DD HH:MM UTC>
- **From:** <mobile-cloud | laptop-local>
- **Project / Repo:** <name or owner/repo>
- **Branch / Commit:** <branch @ short-sha, or N/A>

## Goal
<1–2 sentences describing the objective>

## Completed
- <concise bullet list of finished work>

## Key Decisions
- <decision and brief rationale>

## Files Changed
- `<path>` — <short description>

## Open Questions / Blockers
- <pending decisions, failing tests, or missing access>

## Exact Next Step
<single concrete task or command to resume immediately>
```

## Example Output

```markdown
# Handoff Snapshot
- **Updated:** 2026-12-23 18:45 UTC
- **From:** mobile-cloud
- **Project / Repo:** my-rust-app
- **Branch / Commit:** main @ a1b2c3d

## Goal
Build the loopback HTTP/CONNECT proxy server in Rust using Tokio.

## Completed
- Implemented HTTP/1.x parser, pluggable `UpstreamConnector`, and graceful shutdown.
- Added 6 live Tokio integration tests; all 22 workspace tests pass.

## Key Decisions
- Kept transport backends modular behind a trait for future Tor/WireGuard adapters.

## Files Changed
- `crates/proxy/src/server.rs` — async proxy server
- `crates/proxy/tests/proxy_integration.rs` — integration tests

## Open Questions / Blockers
- Choose between SOCKS5 connector vs. adblock integration next.

## Exact Next Step
Run `cargo test --workspace` on laptop, then implement `Socks5Connector`.
```

Source repository: [gowthamsrivarma0707-commits/device-handoff-skill](https://github.com/gowthamsrivarma0707-commits/device-handoff-skill) (MIT).
