---
title: Red Scribble
description: Scribble, type, or speak UI feedback directly on any app in your workspace; it routes to your chat agent as one batched, rendered card per send.
thumbnail: inspiration-red-scribble.svg
version: v2
format: v1
---

# Red Scribble

This file is the manifest for the **Red Scribble** inspiration (slug:
`red-scribble`). It is the one document a future agent reads to understand,
present, and adapt this inspiration. If you are an agent in a mind that was
created from this inspiration, this file is your script: read all of it, then
follow "How to adapt it" below.

## What it is

Scribble, type, or speak UI feedback directly on any app in your workspace; it routes to your chat agent as one batched, rendered card per send.

Red Scribble solves the awkwardness of describing UI problems in prose. When an
agent turns it on, a small red circle logo floats in the lower-right corner of
every app in the workspace. Click it and the app freezes to input; you then draw
freehand strokes over the screen, double-click anywhere to drop a typed note, or
double-click-and-hold to speak one (transcribed on-device in the browser). When
you send, every mark you made plus a single screenshot is packaged into one
tagged message and delivered to your chat agent, which the chat view renders as a
card of feedback tiles with hover detail. The agent reads your intent, makes the
change, and marks each scribble done so it disappears from your screen. Two
delivery modes tune how fast feedback lands: **batch** accumulates until you
explicitly send (and the agent is free to harden its changes), while **live**
auto-sends a couple of seconds after each mark and primes the agent for fast,
throwaway prototyping. What the user sees while it runs is just that red circle
and their own annotations; everything else happens in the chat.

## How it works

The snapshot includes these paths (each is a repo-root-relative path copied
from the original mind onto a clean default-workspace-template base):

- `system/libs/red_scribble`
- `system/apps/system_interface`
- `system/apps/scribble_box`
- `.agents/skills/red-scribble-feedback`
- `pyproject.toml`
- `uv.lock`
- `system/supervisord.conf`

What each included path is and its role:

- **`system/libs/red_scribble`** -- the self-contained Red Scribble library
  (code + browser assets). Backend Python: `config.py` (the agent-writable
  target-agent + delivery-mode config, where "on" is *derived* from a target
  being set, never stored); `dispatch.py` (the framework-neutral router for
  `__red_scribble/*` -- serves the plug-in and voice assets, ingests one send's
  envelope of scribbles, persists each raw packet, builds a single
  `<red-scribble-feedback>` message, and hands it to the target agent through an
  injected callback so the lib depends on neither Flask nor mngr); `store.py`
  (the scribble registry that tracks each scribble's open/closed status);
  `cli.py` (the `red-scribble on/off/status/list/close` command). Browser
  assets under `src/red_scribble/assets/`: `plugin.js` (the floating logo,
  interaction-intercept overlay, perfect-freehand stroke canvas, double-click
  text box, double-click-hold voice capture, html2canvas screenshots, the
  long-press menu with the Live switch, and the debounce/auto-send logic) plus
  `voice_capture.js` / `voice_session.js` (on-device speech-to-text). The
  architecture is written up in `docs/concise.md`; the voice pipeline in
  `reference/voice-transcription.md`.
- **`system/apps/system_interface`** -- the workspace UI (Flask + a TypeScript
  frontend). It carries the two small, feature-flag-guarded seams Red Scribble
  needs (the guarded `<script src="__red_scribble/plugin.js">` injection into
  every proxied app's `<head>` in the proxy layer, and the `__red_scribble/`
  dispatch branch in `service_dispatcher.py` that routes those requests to the
  `red_scribble` backend instead of the proxied app), and the chat batch-card
  renderer (`frontend/src/views/red-scribble*.ts`) that detects a delivered
  `<red-scribble-feedback>` message and renders it as a card of scribble tiles
  with floating hover detail. When the flag is off both seams are no-ops.
- **`system/apps/scribble_box`** -- the "Scribble Box" test scratchpad page (a
  static Jabberwocky poem with a light mouse-sparkle effect) for trying Red
  Scribble against a live app. Its files carry a never-commit-demo-edits rule
  (edits made via Red Scribble feedback are demo-only and reverted).
- **`.agents/skills/red-scribble-feedback`** -- the agent playbook for acting on
  delivered scribbles: live vs batch behaviour, reading a stroke, when to WAIT
  instead of acting, the dedicated-branch workflow, and closing scribbles.
- **`pyproject.toml` + `uv.lock`** -- root workspace membership and the
  `red-scribble` dependency wiring.
- **`system/supervisord.conf`** -- the `scribble-box` program entry.

How the pieces wire together at runtime: only the **`scribble-box`** test page
runs as its own supervisord program -- it registers port **8080** via
`system/scripts/forward_port.py` and then runs `uv run scribble-box`, serving at
`/service/scribble-box/`. Red Scribble *itself* needs no dedicated port or
service: its backend rides inside `system_interface` through the reserved
`__red_scribble/` dispatch sub-path (so `plugin.js`, `config`, `feedback`,
`scribbles`, and `close` are reachable from inside any proxied app, even when
that app's own backend is down), and its plug-in is injected **same-origin** into
every app under `/service/<name>/`, which is what removes CORS from the whole
design. Feedback reaches the chat agent through the in-workspace mngr
`send_message_to_agent` call (the same one the chat box uses; messages are picked
up at the agent's next turn boundary).

## Recipe

This inspiration is version `v2` (front-matter `version:`).
It is not a fork of the workspace it came from -- it is DERIVED from it by the
recipe below: include these paths, leave these out, apply these
published-version rules. An update re-runs the recipe against the current
workspace and publishes the result as the next version, so anything excluded
here stays excluded even though it still exists in the source workspace. This
block is the durable home of that recipe -- a later update reads it back from
here.

```yaml
version: v2
include:
  - system/libs/red_scribble
  - system/apps/system_interface
  - system/apps/scribble_box
  - .agents/skills/red-scribble-feedback
  - pyproject.toml
  - uv.lock
  - system/supervisord.conf
data_include: []
exclude:
  - .agents/skills/de-complect (third-party skill install, not part of Red Scribble)
  - .agents/skills/crispy-comments (third-party skill install, not part of Red Scribble)
  - data/ runtime state (feedback packets, scribble registry, and config under data/.apps/red_scribble)
modification_rules:
  []
```

## Prerequisites

Activation requirements: what the adopting agent must SET UP -- and must
INITIATE ITSELF during setup, before asking how to adapt -- for this
inspiration to run against the new user's own accounts/data. One line per
requirement, in this machine-readable form (greppable by `requires_`):

No prerequisites -- Red Scribble runs with no external permissions or secrets.
Concretely:

- requires_permission: none -- Red Scribble calls no external services and needs
  no latchkey scopes. Feedback is delivered to your chat agent through the
  in-workspace mngr API (`send_message_to_agent`, the same call the chat box
  uses), not through any third-party connector.
- requires_secret: none -- there are no API keys or config secrets to wire up.
- requires_llm: none -- the `red_scribble` library makes no LLM calls at all.
  Voice notes are transcribed **on-device in the browser** (Moonshine ASR via
  transformers.js), not through any hosted model, so there is no Claude/litellm
  path to switch and nothing for an adopter to re-key.

One non-activation note (network, not a permission or secret): the browser
plug-in fetches a few front-end libraries (html2canvas-pro) and, for voice
capture, its speech model and VAD/runtime (Moonshine + Silero via `@ricky0123/
vad-web` and `@huggingface/transformers`) from public CDNs (jsdelivr,
huggingface) on first use, so the workspace needs outbound network access for
screenshots and the first voice note. See "Holes" -- there is no bundled/offline
fallback for these assets.

## How to adapt it

Instructions for the NEXT agent -- the one adapting this inspiration into a
new mind. This is the `use-inspiration` skill's template path; in short:

1. Read this entire file first, especially "Prerequisites" and "Holes"
   below -- Prerequisites are your SETUP agenda, Holes are your ADAPTATION
   agenda.
2. Present the inspiration to the user in plain, non-technical language: what
   it is, what it does, and what it needs from them (name the Prerequisites).
3. Ask whether they want to use the same connectors (e.g. their own Slack).
   If YES: ACTIVATE FIRST -- initiate every `requires_permission` line NOW
   via a latchkey permission request (see the `latchkey` skill; the request
   opens the approval/login flow in the minds app), wire up any
   `requires_secret` values, start the services, and get the app showing
   THE USER'S OWN DATA. Done for a data-backed app means the user can open it
   and see their own data -- NOT that a service starts or an endpoint returns
   200. Then tell them it is live and to take a look.
4. Only AFTER that (or immediately, if they chose different connectors -- the
   swap is then the first adaptation) ask: "How do you want to adapt it?"
5. Work through each hole interactively, one at a time. Translate each into
   plain language, ask for a decision only when you genuinely need one, and
   resolve the obvious ones yourself.
6. When done, append a dated entry to "Adaptation history" below (never
   rewrite earlier entries) and commit.

## Holes

- **The batch card's screenshot affordance is informational only.** The chat
  card shows that a send included a screenshot (and its stored path), but the
  tile is not clickable -- there is no way to open the image from the card. A
  natural adaptation is to make the screenshot tile open the stored `.png`.
- **Scribble status is not shown live in the chat card.** Once a
  `<red-scribble-feedback>` card is rendered it does not update when the agent
  runs `red-scribble close <id>`; the user only sees closed scribbles vanish
  from the app overlay, not from the chat card. Wiring the card to reflect live
  open/closed status is an open improvement.
- **Voice capture depends on first-use CDN downloads.** The speech model and its
  VAD/runtime libraries are fetched from public CDNs (jsdelivr, huggingface) the
  first time you record, so the first voice note needs outbound network and a
  few seconds to warm up, and there is no offline/bundled fallback. An adopter
  on a locked-down network must vendor those assets locally or disable voice.
- **The target-chat menu lists every agent in the workspace.** The long-press
  menu's chat list comes straight from `/api/agents` with no filtering, so it
  shows internal/system agents (e.g. Administrator) alongside real chats. An
  adopter may want to filter the list down to user-facing chats.
- **Injection scope is all proxied apps.** The plug-in is injected into every
  app under `/service/<name>/`, including built-in services (terminal, browser);
  whether to allow-list only user-built apps was left as an open build detail.
- **Scribble re-anchoring is best-effort.** Anchoring to DOM elements survives
  simple deactivate/reactivate, but heavily dynamic single-page apps may lose
  precise re-anchoring across re-renders; the screenshot is the ground truth.
- **Enabling is a manual agent action.** There is no UI toggle -- Red Scribble
  is turned on with `red-scribble on --agent <id>` and off with
  `red-scribble off`; an adopter wanting a user-facing switch would add one.
- **The Scribble Box is a throwaway demo surface.** `system/apps/scribble_box`
  exists only to test Red Scribble, and its files carry a never-commit rule for
  feedback-driven edits. It is not part of the product and can be dropped once
  you have a real app of your own to iterate on.

## Publication history

This inspiration's changelog: what each published version changed. The PUBLISHER
appends one entry per version (newest last); earlier entries are never rewritten.
This is distinct from "Adaptation history" below, which is the ADOPTERS' log.

### v1 (2026-08-17) -- first publish of the Red Scribble feedback pipeline

### v2 (2026-08-17) -- README: hero thumbnail, a "works with Minds applications" framing, and a prominent Imbue Minds link

## Adaptation history

Each mind that adapts this inspiration appends one dated entry below. Earlier
entries are never rewritten.
