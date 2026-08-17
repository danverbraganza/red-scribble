# red-scribble

A lightweight, framework-agnostic browser plug-in that lets a Minds user give visual/UI
feedback by scribbling, typing, or speaking directly on top of a rendered app. Feedback is
packaged (screenshot + strokes + text + voice transcript + on-screen location + the app it came
from) and delivered to a specific chat's agent for fast iteration.

Red Scribble is designed to be published as a shareable **Inspiration** and remixed into other
minds. See `system/libs/red_scribble/docs/concise.md` for the full requirements and architecture.

## How it plugs in

Everything is served same-origin through the workspace's `system_interface` under
`/service/<name>/`, which is what removes CORS from the design. There are exactly two small,
feature-flag-guarded seams in `system_interface`:

1. **Injection** -- when Red Scribble is enabled, a relative
   `<script src="__red_scribble/plugin.js">` tag is injected into the `<head>` of every proxied
   app's HTML (`inject_plugin`).
2. **Routing** -- requests under the reserved `__red_scribble/` sub-path are handled by this
   lib instead of being forwarded to the app's own backend (`is_red_scribble_path` + `route`).
   The `<app>` in the path tells the backend which app the feedback came from.

When the flag is off, both seams are complete no-ops. Everything else lives here.

## Layout

- `config.py` -- the agent-writable target-agent + delivery-mode setting, persisted under
  `data/.apps/red_scribble/config.json`. "On" is derived from the target being set, not stored.
- `injection.py` -- pure helpers to build/insert the script tag and recognize `__red_scribble/`
  requests.
- `store.py` -- the scribble registry: every user scribble (a stroke group, text entry, or voice
  note) with its open/closed status.
- `dispatch.py` -- framework-neutral request routing: serves `plugin.js`, serves the plug-in's
  config, and ingests feedback packets (persisting the raw packet and handing a distilled
  message to the target agent through injected callbacks).
- `assets/plugin.js` -- the injected plug-in itself.
- `reference/voice-transcription.md` -- the mandatory design for the voice-capture (speech-to-text)
  pipeline: single-mechanism silence-anchored commit-and-slice. Read it before writing voice code.
