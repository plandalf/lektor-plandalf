# Plandalf for Lektor

Add a Buy button to open a Checkout, let visitors pay in an inline Checkout or show time remaining with a Deadline timer. Sellers need a Plandalf account. Free for your first $2k in sales.

Visitors load the script /js/plandalf-sdk.js asynchronously from your Plandalf host over HTTPS once on pages with elements, or throughout the site if you select Load on every page. No API keys or server requests to Plandalf. See https://plandalf.com/docs/help/troubleshooting#csp for restrictive policies.

Setup guide with screenshots: https://plandalf.com/docs/frameworks/lektor

Install the [1.0.0 wheel](https://github.com/plandalf/lektor-plandalf/releases/download/v1.0.0/lektor_plandalf-1.0.0-py3-none-any.whl) with `python -m pip install lektor_plandalf-1.0.0-py3-none-any.whl` in Lektor's environment. Restart Lektor. Add these optional settings to configs/plandalf.ini.

    host = admin.plandalf.dev
    mode = live
    load_on_every_page = no

Use yes to enable sitewide loading. Put the following in the page template, choosing one call per element. To let editors supply the link, add a string field called checkout_link to the model and replace "course" with this.checkout_link. Keep the guard so removal remains safe.

    {% if plandalf is defined %}
      {{ plandalf("buy", "course", label="Join now", align="center", css="buy", size="standard", timer="spring") }}
      {{ plandalf("checkout", "course", mode="live") }}
      {{ plandalf("timer", "spring", frame="inline") }}
    {% endif %}

Put this once before the closing body tag in the shared layout, after all elements.

    {% if plandalf_sdk is defined %}{{ plandalf_sdk() }}{% endif %}

Plandalf host defaults to admin.plandalf.dev. Enter only a hostname ending in .plandalf.dev. Deadline timers need your shop's own host. Default mode is Live. Load on every page is off initially.

Mode (omit for site default, live or test). Add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test.

Use a Checkout link (last path segment) or slug for buttons and inline Checkouts. A Timer slug is required for a Deadline timer and optional on a button. Use letters, digits, underscores and hyphens in slugs. Set Button text with label and CSS class with css.

- Opens as (frame) modal Centred box, slideout Panel from the side, bottom Sheet from the bottom, fullscreen Full screen.
- Shows as (timer frame) inline In the page, bar Floating bar, banner Strip at the top of the page.
- Checkout size (size) standard Standard, compact Compact, wide Wide, fullscreen Full screen.
- Alignment (align) left Left, center Centre, right Right.

Build with lektor build. After installation or removal (python -m pip uninstall lektor-plandalf), rebuild into a clean output directory. A missing or invalid link fails the build with the source file.

Tested with python -m unittest, Lektor 3.3.14, Python 3.12.13 and a built site in Chrome at 1280 and 390 pixels. No test payment was made. MIT licence.
