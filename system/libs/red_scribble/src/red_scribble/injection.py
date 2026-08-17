"""Pure helpers for the two ``system_interface`` seams: injecting the plug-in script into a
proxied app's HTML, and recognizing requests that belong to Red Scribble.

Both are deliberately dependency-free string functions so they can be unit-tested in isolation
and called from ``system_interface`` with a one-line edit each.
"""

from imbue.imbue_common.pure import pure

# The reserved sub-path, relative to each app's ``/service/<app>/`` prefix, under which every
# Red Scribble request lives. It must be relative (no leading slash) so the proxy's absolute-path
# rewriter leaves it alone, and it is resolved by the ``<base href="/service/<app>/">`` tag the
# proxy already injects. The doubled underscore keeps it clear of any real app route.
RED_SCRIBBLE_SUBPATH = "__red_scribble"

# ``defer`` so the plug-in runs after the host app's DOM is parsed; the relative ``src`` resolves
# against the injected ``<base>`` to ``/service/<app>/__red_scribble/plugin.js``.
_SCRIPT_TAG = f'<script src="{RED_SCRIBBLE_SUBPATH}/plugin.js" defer></script>'


@pure
def build_script_tag() -> str:
    """The exact ``<script>`` tag injected into every proxied app when Red Scribble is on."""
    return _SCRIPT_TAG


@pure
def inject_plugin(html_content: str) -> str:
    """Insert the plug-in script tag into ``html_content``.

    Placed just before ``</head>`` when present (so it loads early but after any ``<base>`` the
    proxy injected), else before ``</body>``, else appended. Idempotent: HTML that already
    references the plug-in is returned unchanged, so a double-injection can never duplicate it.
    """
    if _SCRIPT_TAG in html_content:
        return html_content
    if "</head>" in html_content:
        return html_content.replace("</head>", _SCRIPT_TAG + "</head>", 1)
    if "</body>" in html_content:
        return html_content.replace("</body>", _SCRIPT_TAG + "</body>", 1)
    return html_content + _SCRIPT_TAG


@pure
def is_red_scribble_path(path: str) -> bool:
    """Whether a ``/service/<app>/<path>`` request's ``path`` belongs to Red Scribble.

    ``system_interface``'s dispatcher passes the path with the ``/service/<app>/`` prefix already
    stripped, so we match the reserved sub-path directly.
    """
    return path == RED_SCRIBBLE_SUBPATH or path.startswith(RED_SCRIBBLE_SUBPATH + "/")


@pure
def strip_subpath(path: str) -> str:
    """Return the part of a Red Scribble request path after ``__red_scribble/`` (e.g. ``config``).

    ``__red_scribble`` and ``__red_scribble/`` both map to the empty string.
    """
    if path == RED_SCRIBBLE_SUBPATH:
        return ""
    prefix = RED_SCRIBBLE_SUBPATH + "/"
    if path.startswith(prefix):
        return path[len(prefix) :]
    return path
