# elegantfryzjer.pl tooling

[![Lint Python](https://github.com/byrdykevich-max/elegant-fryzjer-tools/actions/workflows/lint-python.yml/badge.svg)](https://github.com/byrdykevich-max/elegant-fryzjer-tools/actions/workflows/lint-python.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Small, dependency-free utility scripts for working on the **elegant-fryzjer**
WordPress site on this OCI VM (no node/npm/pip — pure Python stdlib).

## Screenshotting the live site

The site is reachable only over local loopback with a host-resolve + cert
override, and its gallery images are `loading="lazy"`, so a plain headless
screenshot misses below-the-fold and slow-decoding images. These scripts drive
Chromium over the DevTools/CDP protocol (a minimal raw-socket WebSocket client)
to force eager loading, wait for decode, and capture the full page.

| Script | Purpose |
|---|---|
| `cdp_page.py` | Full-page screenshot of any URL. Forces images eager, **polls until every image finishes loading**, then captures beyond the viewport. Usage: `python3 cdp_page.py <url> <out.png> [port]` |
| `cdp_hours.py` | Element-clipped shot of the opening-hours block. Usage: `python3 cdp_hours.py <url> <out.png> [port]` |
| `cdp_shot.py` | Original full-page gallery shot (lazy-load handling). |
| `cdp_shot_themed.py` | Variant for theme (dark/light) capture. |

All use `--host-resolver-rules="MAP elegantfryzjer.pl 127.0.0.1"` +
`--ignore-certificate-errors` to reach the live site locally, and
`--force-device-scale-factor=2` for retina output.

Requires: `chromium-browser` installed (`sudo dnf install -y chromium`).

## License

Released under the [MIT License](LICENSE).
