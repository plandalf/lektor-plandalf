import re
from html import escape
from urllib.parse import urlsplit

from lektor.context import get_ctx
from lektor.pluginsystem import Plugin
from markupsafe import Markup

MODES = ("live", "test")
OPTIONS = {
    "buy": {
        "label": None,
        "mode": MODES,
        "frame": ("modal", "slideout", "bottom", "fullscreen"),
        "size": ("standard", "compact", "wide", "fullscreen"),
        "timer": None,
        "align": ("left", "center", "right"),
        "css": None,
    },
    "checkout": {"mode": MODES},
    "timer": {"frame": ("inline", "bar", "banner")},
}
SLUG = re.compile(r"[a-zA-Z0-9_-]+")
HOST = re.compile(
    r"([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+plandalf\.dev", re.IGNORECASE | re.ASCII
)
STYLE = "float:none;width:auto;background:#12645d;color:white;padding:.7em 1.3em;border:0;border-radius:8px;font:inherit;cursor:pointer"


def settings(config):
    host = config.get("host", "admin.plandalf.dev")
    mode = config.get("mode", "live")
    every = config.get("load_on_every_page", "no")
    if not isinstance(host, str) or len(host) > 253 or not HOST.fullmatch(host):
        raise ValueError("configs/plandalf.ini: invalid host")
    if mode not in MODES or every not in ("yes", "no"):
        raise ValueError(
            "configs/plandalf.ini: use live or test and yes or no for load_on_every_page"
        )
    return host.lower(), mode, every == "yes"


def render(kind, slug, mode, values):
    if kind not in OPTIONS or not isinstance(slug, str) or not slug:
        raise ValueError(
            "choose buy, checkout or timer and supply a Checkout link or Timer slug"
        )
    if mode not in MODES:
        raise ValueError("invalid default mode")
    if kind != "timer" and re.fullmatch(
        r"https?://[^/\s?#]+/[^\s]*", slug, re.IGNORECASE
    ):
        link = urlsplit(slug)
        if link.username is not None or not link.hostname or "\\" in slug:
            raise ValueError("invalid Checkout link")
        _ = link.port
        slug = link.path.rstrip("/").split("/")[-1]
    for key, value in values.items():
        if key not in OPTIONS[kind] or not isinstance(value, str) or not value.strip():
            raise ValueError(f"invalid option {key}")
        choices = OPTIONS[kind][key]
        if choices and value not in choices:
            raise ValueError(f"choose {key} from {choices}")

    if not SLUG.fullmatch(slug) or not SLUG.fullmatch(values.get("timer", "ok")):
        raise ValueError("invalid Checkout link or Timer slug")
    mode = values.get("mode", mode)
    if kind == "timer":
        return f'<div data-plandalf-promo="{slug}" data-plandalf-frame="{values.get("frame", "inline")}"></div>'
    if kind == "checkout":
        return f'<div data-plandalf-mount="{slug}" data-plandalf-mode="{mode}" style="margin:1em 0; isolation: isolate; width: 100%"></div>'
    values = {"size": "standard", **values}
    extra = "".join(
        f' data-plandalf-{attr}="{values[key]}"'
        for key, attr in (("size", "size"), ("timer", "apply-promo"))
        if key in values
    )
    return (
        f'<div style="margin:1em 0; text-align:{values.get("align", "left")}">'
        f'<button type="button" class="{escape(values.get("css", "plandalf-button"))}" style="{STYLE}" '
        f'data-plandalf-present="{slug}" data-plandalf-mode="{mode}" '
        f'data-plandalf-frame="{values.get("frame", "modal")}"{extra}>{escape(values.get("label", "Buy now"))}</button></div>'
    )


class PlandalfPlugin(Plugin):
    name = "Plandalf"
    description = "Buy buttons, inline Checkouts and Deadline timers for Lektor"

    def on_setup_env(self, **extra):
        self.env.jinja_env.globals.update(plandalf=self.element, plandalf_sdk=self.sdk)

    def element(self, kind=None, link=None, **options):
        ctx = get_ctx()
        _, mode, _ = settings(self.get_config())
        try:
            html = render(kind, link, mode, options)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{ctx.source.source_filename}: {exc}") from exc
        ctx.cache["plandalf.used"] = True
        return Markup(html)

    def sdk(self):
        cache = get_ctx().cache
        host, _, always = settings(self.get_config())
        if cache.get("plandalf.sent") or not (always or cache.get("plandalf.used")):
            return ""
        cache["plandalf.sent"] = True
        return Markup(
            f'<script async src="https://{host}/js/plandalf-sdk.js"></script>'
        )
