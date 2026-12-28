# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright>=1.50"]
# ///
"""Look at a page the way a user would, and report what a machine can find.

uv run look.py <page.html or URL> <output folder>
Screenshots at 1440 and 390 pixels, light and dark. Exit code 1 when something is wrong.
"""
import sys
from pathlib import Path

from playwright.sync_api import Error, sync_playwright

PROBE = r"""() => {
  const out = [];
  const name = e => (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/)[0] : '') + ' "' + (e.innerText || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 40) + '"');
  const add = (kind, e) => out.push([kind, name(e)]);
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = 1;
  const ctx = canvas.getContext('2d', {willReadFrequently: true});
  const rgba = c => { ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = c; ctx.fillRect(0, 0, 1, 1); const d = ctx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
  const lum = c => { const f = c.slice(0, 3).map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]; };
  const base = matchMedia('(prefers-color-scheme: dark)').matches && getComputedStyle(document.documentElement).colorScheme.includes('dark') ? [18, 18, 18, 1] : [255, 255, 255, 1];
  const behind = e => { const stack = []; for (let n = e; n; n = n.parentElement) { const s = getComputedStyle(n); if (s.backgroundImage !== 'none') return null; const c = rgba(s.backgroundColor); if (c[3]) stack.push(c); if (c[3] === 1) break; if (['absolute', 'fixed'].includes(s.position) && !c[3]) return null; } return stack.reverse().reduce((b, c) => over(c, b), base); };
  const seen = e => e.checkVisibility({checkVisibilityCSS: true}) && e.getBoundingClientRect().width > 1;
  if (document.documentElement.scrollWidth > innerWidth + 1) {
    const wide = [...document.body.querySelectorAll('*')].filter(e => seen(e) && e.getBoundingClientRect().right > innerWidth + 1 && ![...e.children].some(c => c.getBoundingClientRect().right > innerWidth + 1));
    out.push(['scrolls sideways', wide.slice(0, 3).map(name).join(', ') || 'page']);
  }
  for (const e of document.body.querySelectorAll('*')) {
    if (!seen(e) || e.closest('svg')) continue;
    const s = getComputedStyle(e);
    if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) {
      let alpha = 1; for (let n = e; n; n = n.parentElement) alpha *= Number(getComputedStyle(n).opacity);
      if (alpha < 0.1 && !e.closest('[aria-hidden=true]')) add('text stays invisible', e);
      else if (!e.closest(':disabled,[aria-disabled=true]')) {
        const bg = behind(e);
        if (bg) { const c = rgba(s.color); c[3] *= alpha; const a = lum(over(c, bg)), b = lum(bg), r = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); const size = parseFloat(s.fontSize), large = size >= 24 || (size >= 18.66 && Number(s.fontWeight) >= 700); if (r < (large ? 3 : 4.5)) add('contrast ' + r.toFixed(1), e); }
      }
      if (parseFloat(s.fontSize) < 11) add('text under 11 px', e);
      if (e.scrollWidth > e.clientWidth + 2 && s.overflowX === 'hidden' && s.textOverflow !== 'ellipsis' && e.clientWidth) add('text is cut off', e);
    }
    if (e.matches('button,a[href],input,select,textarea,[role=button]')) {
      const r = e.getBoundingClientRect(), field = e.matches('input,select,textarea');
      const label = (e.innerText || '').trim() || e.getAttribute('aria-label') || e.getAttribute('aria-labelledby') || e.title || (e.querySelector('img[alt]:not([alt=""]),svg title') ? 'x' : '') || (field && (e.labels.length || ['hidden', 'submit', 'button'].includes(e.type)) ? 'x' : '');
      if (!label) add('no label', e);
      if (innerWidth < 500 && !field && s.display !== 'inline' && Math.min(r.width, r.height) < 32) add('small touch target', e);
      if (e.matches('a[href="#"],a[href=""]')) add('link goes nowhere', e);
    }
    if (e.matches('div[onclick],span[onclick]') && !e.hasAttribute('role')) add('clickable but not a button', e);
    if (e.matches('img') && !e.hasAttribute('alt')) add('image without alt', e);
    if (e.matches('img') && e.complete && !e.naturalWidth) out.push(['image does not load', e.src.slice(0, 100)]);
  }
  if (!document.title) out.push(['page has no title', '']);
  if (!document.documentElement.lang) out.push(['page has no lang', '']);
  return out;
}"""
LOOPS = "() => document.getAnimations().filter(a => a.playState === 'running' && a.effect.getComputedTiming().iterations === Infinity && a.effect.getKeyframes().some(k => k.transform || k.translate || k.left || k.top)).length"
SCROLL = "async () => { for (let y = 0; y < document.body.scrollHeight && y < 30000; y += innerHeight / 2) { scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); } scrollTo(0, 0); await new Promise(r => setTimeout(r, 900)); }"


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    page_path, out = sys.argv[1], Path(sys.argv[2])
    url = page_path if "://" in page_path else Path(page_path).resolve().as_uri()
    out.mkdir(parents=True, exist_ok=True)
    found = {}
    with sync_playwright() as p:
        browser = None
        for options in ({}, {"channel": "chrome"}, {"channel": "msedge"}):
            try:
                browser = p.chromium.launch(**options)
                break
            except Error:
                continue
        if not browser:
            sys.exit("no browser: run  uv run --with playwright playwright install chromium")
        for width, height in ((1440, 900), (390, 844)):
            for scheme in ("light", "dark"):
                where = f"{width} {scheme}"
                tab = browser.new_context(viewport={"width": width, "height": height}, color_scheme=scheme).new_page()
                tab.on("console", lambda m: m.type == "error" and found.setdefault(("console error", m.text[:200]), set()).add(where))
                tab.on("pageerror", lambda e: found.setdefault(("script error", str(e)[:200]), set()).add(where))
                tab.goto(url, wait_until="load")
                tab.wait_for_timeout(600)
                tab.screenshot(path=out / f"{width}-{scheme}-first.png")
                tab.evaluate(SCROLL)
                for kind, what in tab.evaluate(PROBE):
                    found.setdefault((kind, what), set()).add(where)
                tab.screenshot(path=out / f"{width}-{scheme}.png", full_page=True)
                tab.context.close()
        tab = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce").new_page()
        tab.goto(url, wait_until="load")
        tab.wait_for_timeout(600)
        if loops := tab.evaluate(LOOPS):
            found[("moves although reduced motion is on", f"{loops} endless animations")] = {"1440"}
        browser.close()
    sys.stdout.reconfigure(encoding="utf-8")
    for (kind, what), where in sorted(found.items()):
        print(f"{kind} | {what} | {'everywhere' if len(where) == 4 else ', '.join(sorted(where))}")
    print(f"{len(found)} findings. Now open the screenshots: {', '.join(sorted(f.name for f in out.glob('*.png')))} in {out}")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
