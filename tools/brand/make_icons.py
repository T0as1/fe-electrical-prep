#!/usr/bin/env python3
"""
Draws the brand assets from Volt, the robot in src/game/Robot.tsx, and renders
them to PNG with headless Chrome:

  assets/images/icon.png                      1024 × 1024, the store icon (full-bleed square)
  assets/images/android-icon-foreground.png   512 × 512, Android adaptive foreground (transparent)
  assets/images/android-icon-background.png   512 × 512, Android adaptive background
  assets/images/android-icon-monochrome.png   432 × 432, Android themed-icon silhouette
  assets/images/splash-icon.png               512 × 512, splash mark on a transparent background
  assets/images/favicon.png                   48 × 48
  public/favicon.png                          64 × 64
  public/icon-192.png, public/icon-512.png    the web app manifest icons (maskable: full-bleed)
  public/apple-touch-icon.png                 180 × 180
  public/og.png                               1200 × 630, the link preview card

  python3 tools/brand/make_icons.py
"""
import asyncio
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLUE = '#1F6FEB'
BLUE_DARK = '#1452B8'
NAVY = '#0F1A2E'
BODY = '#E9EEF6'
PANEL = '#C9D4E3'
DARK = '#2B3442'
FACE = '#1C232E'
LIGHT = '#FFD54F'
ACCENT = '#5EE1FF'
SANS = '-apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif'


def head(cx: float, cy: float, scale: float, antenna: bool = True, happy: bool = False) -> str:
    """Volt's head, centred on (cx, cy); scale 1 is the 120-unit view box of Robot.tsx."""
    # In the component the head spans x 22..98, y 1..70 (with antenna); centre it on (60, 36).
    parts = [f'<g transform="translate({cx} {cy}) scale({scale}) translate(-60 -36)">']
    if antenna:
        parts.append(f'<line x1="60" y1="18" x2="60" y2="7" stroke="{DARK}" stroke-width="3" stroke-linecap="round"/>')
        parts.append(f'<circle cx="60" cy="6" r="5" fill="{LIGHT}"/>')
        parts.append(f'<circle cx="60" cy="6" r="9" fill="{LIGHT}" opacity="0.3"/>')
    parts.append(f'<rect x="28" y="18" width="64" height="52" rx="16" fill="{BODY}"/>')
    parts.append(f'<rect x="36" y="28" width="48" height="32" rx="10" fill="{FACE}"/>')
    if happy:
        parts.append('<path d="M 42 45 Q 49 36 56 45" stroke="#FFFFFF" stroke-width="3" fill="none" stroke-linecap="round"/>')
        parts.append('<path d="M 64 45 Q 71 36 78 45" stroke="#FFFFFF" stroke-width="3" fill="none" stroke-linecap="round"/>')
        parts.append('<path d="M 51 51 Q 60 58 69 51" stroke="#FFFFFF" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    else:
        parts.append('<circle cx="49" cy="42" r="6.5" fill="#FFFFFF"/><circle cx="71" cy="42" r="6.5" fill="#FFFFFF"/>')
        parts.append(f'<circle cx="50.5" cy="43" r="3.2" fill="{FACE}"/><circle cx="72.5" cy="43" r="3.2" fill="{FACE}"/>')
        parts.append('<circle cx="52" cy="41" r="1.2" fill="#FFFFFF"/><circle cx="74" cy="41" r="1.2" fill="#FFFFFF"/>')
        parts.append('<path d="M 53 53 Q 60 57 67 53" stroke="#FFFFFF" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
    parts.append(f'<rect x="22" y="36" width="8" height="16" rx="3" fill="{DARK}"/><rect x="90" y="36" width="8" height="16" rx="3" fill="{DARK}"/>')
    parts.append('</g>')
    return ''.join(parts)


def robot(cx: float, cy: float, scale: float, happy: bool = True) -> str:
    """The whole robot at stage 3 (arms and antenna), standing, centred on (cx, cy)."""
    parts = [f'<g transform="translate({cx} {cy}) scale({scale}) translate(-60 -75)">']
    parts.append('<ellipse cx="60" cy="134" rx="24" ry="4.5" fill="rgba(0,0,0,0.18)"/>')
    parts.append(f'<rect x="10" y="82" width="13" height="32" rx="6.5" fill="{BODY}"/><rect x="97" y="82" width="13" height="32" rx="6.5" fill="{BODY}"/>')
    parts.append(f'<circle cx="16.5" cy="117" r="6.5" fill="{DARK}"/><circle cx="103.5" cy="117" r="6.5" fill="{DARK}"/>')
    parts.append(f'<rect x="52" y="64" width="16" height="14" rx="3" fill="{DARK}"/>')
    parts.append(f'<rect x="26" y="76" width="68" height="48" rx="16" fill="{BODY}"/>')
    parts.append(f'<rect x="38" y="86" width="44" height="28" rx="9" fill="{PANEL}"/>')
    parts.append(f'<rect x="48" y="96" width="24" height="4" rx="2" fill="{DARK}" opacity="0.35"/><rect x="48" y="104" width="16" height="4" rx="2" fill="{DARK}" opacity="0.35"/>')
    parts.append('</g>')
    parts.append(head(cx, cy + (36 - 75) * scale, scale, antenna=True, happy=happy))
    return ''.join(parts)


def svg(width: int, height: int, body: str, background: str | None = None) -> str:
    bg = f'<rect width="{width}" height="{height}" fill="{background}"/>' if background else ''
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/>'
        f'<stop offset="1" stop-color="{BLUE_DARK}"/></linearGradient></defs>{bg}{body}</svg>'
    )


def icon_svg(size: int = 1024) -> str:
    # Full-bleed gradient square; iOS and the web round the corners themselves.
    k = size / 1024
    return svg(size, size, f'<rect width="{size}" height="{size}" fill="url(#bg)"/>' + head(512 * k, 540 * k, 10.6 * k))


def adaptive_svg(size: int = 512) -> str:
    # Android keeps the inner 66%: the mark stays inside a circle of 0.66 × size around the centre.
    return svg(size, size, head(size / 2, size * 0.52, size / 135))


def adaptive_background_svg(size: int = 512) -> str:
    return svg(size, size, f'<rect width="{size}" height="{size}" fill="url(#bg)"/>')


def monochrome_svg(size: int = 432) -> str:
    """A white silhouette of the head with the face cut out, for Android themed icons."""
    k = size / 135
    cx, cy = size / 2, size * 0.52
    mark = (
        f'<mask id="cut"><rect width="{size}" height="{size}" fill="#FFF"/>'
        f'<g transform="translate({cx} {cy}) scale({k}) translate(-60 -36)"><rect x="36" y="28" width="48" height="32" rx="10" fill="#000"/></g></mask>'
        f'<g mask="url(#cut)"><g transform="translate({cx} {cy}) scale({k}) translate(-60 -36)" fill="#FFFFFF">'
        f'<rect x="58.5" y="7" width="3" height="12"/><circle cx="60" cy="6" r="5"/>'
        f'<rect x="28" y="18" width="64" height="52" rx="16"/><rect x="22" y="36" width="8" height="16" rx="3"/><rect x="90" y="36" width="8" height="16" rx="3"/>'
        f'</g></g>'
        f'<g transform="translate({cx} {cy}) scale({k}) translate(-60 -36)" fill="#FFFFFF">'
        f'<circle cx="49" cy="42" r="6.5"/><circle cx="71" cy="42" r="6.5"/>'
        f'<path d="M 53 53 Q 60 57 67 53" stroke="#FFFFFF" stroke-width="2.5" fill="none" stroke-linecap="round"/></g>'
    )
    return svg(size, size, mark)


def splash_svg(size: int = 512) -> str:
    return svg(size, size, head(size / 2, size * 0.52, size / 135))


def favicon_svg(size: int) -> str:
    r = size * 0.22
    return svg(size, size, f'<rect width="{size}" height="{size}" rx="{r}" fill="url(#bg)"/>' + head(size / 2, size * 0.53, size / 96))


def og_svg() -> str:
    w, h = 1200, 630
    text = (
        f'<text x="80" y="250" font-family="Space Grotesk" font-weight="700" font-size="74" fill="#FFFFFF" letter-spacing="-2">FE Electrical</text>'
        f'<text x="80" y="330" font-family="Space Grotesk" font-weight="700" font-size="74" fill="#FFFFFF" letter-spacing="-2">Exam Prep</text>'
        f'<text x="82" y="392" font-family="{SANS}" font-size="27" fill="#B9C6DA">400+ original practice questions, each with a worked</text>'
        f'<text x="82" y="430" font-family="{SANS}" font-size="27" fill="#B9C6DA">explanation, and timed mock exams in the real exam\'s</text>'
        f'<text x="82" y="468" font-family="{SANS}" font-size="27" fill="#B9C6DA">proportions. 30 questions are free, no account needed.</text>'
        f'<rect x="80" y="510" width="196" height="44" rx="22" fill="{BLUE}"/>'
        f'<text x="178" y="539" text-anchor="middle" font-family="Space Grotesk" font-weight="700" font-size="21" fill="#FFFFFF">Free web beta</text>'
        f'<text x="300" y="539" font-family="{SANS}" font-size="21" fill="#7F8FA8">t0as1.github.io/fe-electrical-prep</text>'
    )
    grid = ''.join(
        f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#FFFFFF" stroke-opacity="0.04"/>' for x in range(0, w, 60)
    ) + ''.join(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#FFFFFF" stroke-opacity="0.04"/>' for y in range(0, h, 60))
    glow = f'<circle cx="1000" cy="320" r="200" fill="{BLUE}" opacity="0.25"/>'
    return svg(w, h, grid + glow + robot(1000, 320, 2.8) + text, background=NAVY)


async def render(jobs: list[tuple[str, str, int, int]]) -> None:
    from playwright.async_api import async_playwright

    import base64

    font = os.path.join(ROOT, 'public', 'fonts', 'SpaceGrotesk-Bold.woff2')
    with open(font, 'rb') as f:
        data = base64.b64encode(f.read()).decode('ascii')
    css = (
        f"@font-face {{ font-family: 'Space Grotesk'; font-weight: 700; src: url('data:font/woff2;base64,{data}') format('woff2'); }}"
        ' body { margin: 0; }'
    )
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for path, markup, w, h in jobs:
            page = await browser.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1)
            await page.set_content(f'<!doctype html><html><head><style>{css}</style></head><body>{markup}</body></html>')
            await page.evaluate('document.fonts.ready')
            await page.wait_for_timeout(100)
            await page.screenshot(path=path, omit_background=True, clip={'x': 0, 'y': 0, 'width': w, 'height': h})
            await page.close()
            print(path, os.path.getsize(path))
        await browser.close()


def main() -> None:
    assets = os.path.join(ROOT, 'assets', 'images')
    public = os.path.join(ROOT, 'public')
    os.makedirs(assets, exist_ok=True)
    jobs = [
        (os.path.join(assets, 'icon.png'), icon_svg(), 1024, 1024),
        (os.path.join(assets, 'android-icon-foreground.png'), adaptive_svg(512), 512, 512),
        (os.path.join(assets, 'android-icon-background.png'), adaptive_background_svg(512), 512, 512),
        (os.path.join(assets, 'android-icon-monochrome.png'), monochrome_svg(432), 432, 432),
        (os.path.join(assets, 'splash-icon.png'), splash_svg(512), 512, 512),
        (os.path.join(assets, 'favicon.png'), favicon_svg(48), 48, 48),
        (os.path.join(public, 'favicon.png'), favicon_svg(64), 64, 64),
        (os.path.join(public, 'icon-192.png'), icon_svg(192), 192, 192),
        (os.path.join(public, 'icon-512.png'), icon_svg(512), 512, 512),
        (os.path.join(public, 'apple-touch-icon.png'), favicon_svg(180), 180, 180),
        (os.path.join(public, 'og.png'), og_svg(), 1200, 630),
    ]
    asyncio.run(render(jobs))
    # The store icon must be opaque; flatten it in case of any transparency.
    subprocess.run([sys.executable, '-c', f"from PIL import Image; im=Image.open('{jobs[0][0]}').convert('RGB'); im.save('{jobs[0][0]}')"], check=True)


if __name__ == '__main__':
    main()
