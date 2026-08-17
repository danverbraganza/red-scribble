"""Unit tests for the pure injection/routing helpers."""

from red_scribble.injection import RED_SCRIBBLE_SUBPATH
from red_scribble.injection import build_script_tag
from red_scribble.injection import inject_plugin
from red_scribble.injection import is_red_scribble_path
from red_scribble.injection import strip_subpath


def test_script_tag_is_relative_and_points_at_plugin() -> None:
    tag = build_script_tag()
    assert 'src="__red_scribble/plugin.js"' in tag
    # Must be a relative path (no leading slash) so the proxy's absolute-path rewriter leaves it.
    assert 'src="/' not in tag


def test_inject_before_head_close() -> None:
    html = "<html><head><title>x</title></head><body>hi</body></html>"
    out = inject_plugin(html)
    assert out.count(build_script_tag()) == 1
    assert out.index(build_script_tag()) < out.index("</head>")


def test_inject_is_idempotent() -> None:
    html = "<html><head></head><body></body></html>"
    once = inject_plugin(html)
    twice = inject_plugin(once)
    assert once == twice
    assert twice.count(build_script_tag()) == 1


def test_inject_falls_back_to_body_then_append() -> None:
    body_only = "<body>content</body>"
    assert build_script_tag() in inject_plugin(body_only)
    bare = "just text"
    assert inject_plugin(bare) == bare + build_script_tag()


def test_is_red_scribble_path() -> None:
    assert is_red_scribble_path(RED_SCRIBBLE_SUBPATH)
    assert is_red_scribble_path("__red_scribble/config")
    assert is_red_scribble_path("__red_scribble/plugin.js")
    assert not is_red_scribble_path("index.html")
    assert not is_red_scribble_path("api/__red_scribble/x")


def test_strip_subpath() -> None:
    assert strip_subpath("__red_scribble/config") == "config"
    assert strip_subpath("__red_scribble") == ""
    assert strip_subpath("__red_scribble/") == ""
    assert strip_subpath("__red_scribble/a/b") == "a/b"
