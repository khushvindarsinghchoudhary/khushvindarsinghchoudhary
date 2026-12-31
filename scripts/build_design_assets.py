#!/usr/bin/env python3
"""Generate cohesive Swiss monochrome editorial SVG assets (dark + light pairs)."""

import html
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

DARK = {
    "bg": "#09090b",
    "card": "#111114",
    "pill_bg": "#18181b",
    "border": "#27272a",
    "border_strong": "#3f3f46",
    "text": "#fafafa",
    "muted": "#a1a1aa",
    "dim": "#71717a",
    "faint": "#52525b",
    "dot_opacity": "0.06",
    "dot_color": "#ffffff",
}

LIGHT = {
    "bg": "#f5f4f0",
    "card": "#ffffff",
    "pill_bg": "#efede7",
    "border": "#d4d4d8",
    "border_strong": "#a1a1aa",
    "text": "#111113",
    "muted": "#52525b",
    "dim": "#71717a",
    "faint": "#a1a1aa",
    "dot_opacity": "0.075",
    "dot_color": "#0f0f14",
}

SECTIONS = [
    ("01", "ABOUT", "PROFILE & FOCUS"),
    ("02", "SELECTED WORK", "6 FEATURED PROJECTS"),
    ("03", "OPEN SOURCE", "20 VERIFIED PRS"),
    ("04", "TELEMETRY", "AUTO-UPDATED DAILY"),
    ("05", "STACK", "CORE TECHNOLOGIES"),
]

PROJECTS = [
    (
        "perplexity",
        "01",
        "IN-BROWSER AI",
        "Perplexity Explorer",
        "DistilGPT-2 (q8) via ONNX WebAssembly —",
        "token surprise heatmaps & Plotly charts.",
        ["ONNX", "WASM", "Plotly"],
        "perplexity-explorer-murex.vercel.app",
    ),
    (
        "groq",
        "02",
        "LLM TELEMETRY",
        "Groq Inference Lab",
        "Real-time SSE streaming lab exposing TTFT,",
        "TPS, quotas & prompt pattern heuristics.",
        ["SSE", "TTFT / TPS", "Groq"],
        "groq-playground-beta.vercel.app",
    ),
    (
        "latent",
        "03",
        "EMBEDDINGS",
        "LatentStudio",
        "Zero-build subword tokenizer, client-side",
        "PCA 3D latent space & cluster tracer.",
        ["PCA 3D", "Tokenizer", "Plotly"],
        "llm-pipeline-explorer-sable.vercel.app",
    ),
    (
        "coderoller",
        "04",
        "TEAM PROJECT",
        "Coderoller",
        "20-route web UI & analytics dashboard",
        "for a local-first coding time tracker.",
        ["Vite", "Tailwind", "Chart.js"],
        "code-roller-website.vercel.app",
    ),
    (
        "portfolio",
        "05",
        "PORTFOLIO",
        "Monochrome Portfolio",
        "Obsidian SSR developer portfolio with 3D",
        "particle canvas & Obsidian Skill Graph.",
        ["React", "Canvas", "SSR"],
        "khush-porfolio.vercel.app",
    ),
    (
        "filecli",
        "06",
        "PYTHON CLI",
        "File Manager CLI",
        "Zero-dependency Python 3 terminal utility",
        "for recursive listing & guarded CRUD.",
        ["Python 3", "pathlib", "os"],
        "github.com/.../File_handling",
    ),
]

# Crisp single-color geometric glyphs inside 24x24 viewBox
STACK_ITEMS = [
    (
        "Python",
        "LANGUAGE",
        '<path d="M12 2.5C8.5 2.5 8.8 4 8.8 4v2.3h3.4v.8H6.5C4.5 7.1 3.5 8.8 3.5 11.4s1 4.2 3 4.2h1.4v-2c0-1.9 1.4-3.1 3.2-3.1h3.5c1.5 0 2.6-1.1 2.6-2.5V5.1c0-1.5-1.3-2.6-5.2-2.6zm-1.6 1.5a.8.8 0 1 1 0 1.6.8.8 0 0 1 0-1.6zM12 21.5c3.5 0 3.2-1.5 3.2-1.5v-2.3h-3.4v-.8h5.7c2 0 3-1.7 3-4.3s-1-4.2-3-4.2h-1.4v2c0 1.9-1.4 3.1-3.2 3.1H9.4c-1.5 0-2.6 1.1-2.6 2.5v2.9c0 1.5 1.3 2.6 5.2 2.6zm1.6-1.5a.8.8 0 1 1 0-1.6.8.8 0 0 1 0 1.6z" fill="{fg}"/>',
    ),
    (
        "HTML5",
        "MARKUP",
        '<path fill-rule="evenodd" clip-rule="evenodd" d="M3 2l1.64 18.23L12 22.3l7.36-2.07L21 2H3zm13.94 6.13H9.3l.2 2.25h7.24l-.56 6.2L12 17.74l-4.18-1.16-.29-3.2h2.2l.15 1.62 2.12.57 2.12-.57.22-2.46H7.45l-.6-6.58h10.3l-.21 2.17z" fill="{fg}"/>',
    ),
    (
        "CSS3",
        "STYLING",
        '<path fill-rule="evenodd" clip-rule="evenodd" d="M3 2l1.64 18.23L12 22.3l7.36-2.07L21 2H3zm14.31 3.96l-1.02 11.46L12 18.61l-4.29-1.19-.29-3.27h2.18l.15 1.66 2.25.61 2.25-.61.24-2.67H9.14l-.19-2.16h5.72l.2-2.25H6.88l-.2-2.17h10.63z" fill="{fg}"/>',
    ),
    (
        "Git",
        "VERSION CONTROL",
        '<path d="M21.2 11.1L12.9 2.8a1.25 1.25 0 0 0-1.8 0L9.3 4.6l2.2 2.2a1.5 1.5 0 0 1 1.9 1.9l2.1 2.1a1.5 1.5 0 1 1-.9.9l-2-2v5.1a1.5 1.5 0 1 1-1.2 0V9.5a1.5 1.5 0 0 1-.8-2L8.4 5.3 2.8 11a1.25 1.25 0 0 0 0 1.8l8.3 8.3a1.25 1.25 0 0 0 1.8 0l8.3-8.2a1.25 1.25 0 0 0 0-1.8z" fill="{fg}"/>',
    ),
    (
        "GitHub",
        "COLLABORATION",
        '<path d="M12 2.2a9.8 9.8 0 0 0-3.1 19.1c.5.1.7-.2.7-.5v-1.7c-2.7.6-3.3-1.2-3.3-1.2-.5-1.1-1.1-1.4-1.1-1.4-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.3 1.1 2.9.8.1-.7.3-1.1.6-1.3-2.2-.2-4.5-1.1-4.5-4.9 0-1.1.4-2 1-2.6-.1-.3-.4-1.3.1-2.6 0 0 .8-.3 2.7 1a9.4 9.4 0 0 1 4.9 0c1.9-1.3 2.7-1 2.7-1 .5 1.3.2 2.3.1 2.6.6.7 1 1.5 1 2.6 0 3.8-2.3 4.7-4.5 4.9.4.3.7.9.7 1.9v2.8c0 .3.2.6.7.5A9.8 9.8 0 0 0 12 2.2z" fill="{fg}"/>',
    ),
    (
        "Vercel",
        "DEPLOYMENT",
        '<path d="M12 4L21.2 20H2.8L12 4z" fill="{fg}"/>',
    ),
]


def render_section(num, title, right_label, p, suffix):
    grad_id = f"secRule_{num}_{suffix}"
    label = f"{num} / {title}"
    # Approximate start of rule after monospace label
    rule_x = 30 + len(label) * 7.7 + 16
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 30" width="880" height="30" role="img" aria-label="{html.escape(label)}">
  <defs>
    <linearGradient id="{grad_id}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{p['border_strong']}" stop-opacity="0.9" />
      <stop offset="100%" stop-color="{p['border']}" stop-opacity="0.25" />
    </linearGradient>
  </defs>
  <rect x="2" y="12.5" width="5" height="5" transform="rotate(45 4.5 15)" fill="{p['text']}" />
  <text x="18" y="19" fill="{p['text']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11" font-weight="600" letter-spacing="1.6">{html.escape(label)}</text>
  <line x1="{rule_x:.0f}" y1="15" x2="730" y2="15" stroke="url(#{grad_id})" stroke-width="1" />
  <text x="876" y="19" text-anchor="end" fill="{p['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" letter-spacing="1.2">{html.escape(right_label)}</text>
</svg>
"""


def render_project_card(slug, idx, category, title, line1, line2, tags, url_label, p, suffix):
    pat_id = f"pdot_{slug}_{suffix}"
    # Render compact pills
    pill_parts = []
    px = 22
    for tag in tags:
        pw = max(46, int(len(tag) * 6.8 + 20))
        pill_parts.append(
            f'<rect x="{px}" y="100" width="{pw}" height="20" rx="4" fill="{p["pill_bg"]}" stroke="{p["border"]}" stroke-width="0.9" />'
            f'<text x="{px + pw / 2:.1f}" y="113.5" text-anchor="middle" fill="{p["muted"]}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5">{html.escape(tag)}</text>'
        )
        px += pw + 7
    pills_svg = "\n  ".join(pill_parts)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 430 162" width="430" height="162" role="img" aria-label="{html.escape(title)} — {html.escape(category)}">
  <defs>
    <pattern id="{pat_id}" width="18" height="18" patternUnits="userSpaceOnUse">
      <circle cx="1.2" cy="1.2" r="0.8" fill="{p['dot_color']}" fill-opacity="{p['dot_opacity']}" />
    </pattern>
  </defs>

  <rect x="0.5" y="0.5" width="429" height="161" rx="12" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1" />
  <rect x="1" y="1" width="428" height="160" rx="11.5" fill="url(#{pat_id})" />

  <!-- Top kicker row -->
  <text x="22" y="25" fill="{p['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5" font-weight="500" letter-spacing="1.2">{html.escape(idx)} · {html.escape(category)}</text>
  <text x="408" y="26" text-anchor="end" fill="{p['muted']}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="14">↗</text>
  <line x1="22" y1="36" x2="408" y2="36" stroke="{p['border']}" stroke-width="0.9" stroke-opacity="0.7" />

  <!-- Title & 2-line architectural summary -->
  <text x="22" y="61" fill="{p['text']}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="18.5" font-weight="700" letter-spacing="-0.25">{html.escape(title)}</text>
  <text x="22" y="79" fill="{p['muted']}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="11.8">{html.escape(line1)}</text>
  <text x="22" y="93" fill="{p['muted']}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="11.8">{html.escape(line2)}</text>

  <!-- Tech pills -->
  {pills_svg}

  <!-- Bottom link footer -->
  <line x1="22" y1="132" x2="408" y2="132" stroke="{p['border']}" stroke-width="0.8" stroke-opacity="0.55" />
  <circle cx="26" cy="146" r="2.2" fill="{p['dim']}" />
  <text x="35" y="149.5" fill="{p['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.5">{html.escape(url_label)}</text>
</svg>
"""


def render_stack(p):
    tiles = []
    tile_w = 136
    gap = 12.8
    for i, (name, sub, glyph) in enumerate(STACK_ITEMS):
        x = i * (tile_w + gap)
        glyph_rendered = glyph.format(fg=p["text"])
        tiles.append(
            f"""<g transform="translate({x:.1f}, 0)">
    <rect x="0.5" y="0.5" width="{tile_w - 1}" height="96" rx="10" fill="{p['card']}" stroke="{p['border']}" stroke-width="1" />
    <g transform="translate(56, 18)">{glyph_rendered}</g>
    <text x="{tile_w / 2:.1f}" y="65" text-anchor="middle" fill="{p['text']}" font-family="ui-sans-serif, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13.5" font-weight="600">{html.escape(name)}</text>
    <text x="{tile_w / 2:.1f}" y="81" text-anchor="middle" fill="{p['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="8.2" letter-spacing="0.9">{html.escape(sub)}</text>
  </g>"""
        )
    tiles_svg = "\n  ".join(tiles)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 98" width="880" height="98" role="img" aria-label="Core Technologies: Python, HTML5, CSS3, Git, GitHub, Vercel">
  {tiles_svg}
</svg>
"""


def render_footer(p, suffix):
    gid = f"footRule_{suffix}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 54" width="880" height="54" role="img" aria-label="Khushvindar Singh Choudhary — Newton School of Technology, Pune">
  <defs>
    <linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{p['border']}" stop-opacity="0.0" />
      <stop offset="50%" stop-color="{p['border_strong']}" stop-opacity="0.8" />
      <stop offset="100%" stop-color="{p['border']}" stop-opacity="0.0" />
    </linearGradient>
  </defs>
  <line x1="20" y1="10" x2="860" y2="10" stroke="url(#{gid})" stroke-width="1" />
  <rect x="437" y="7" width="6" height="6" transform="rotate(45 440 10)" fill="{p['bg']}" stroke="{p['border_strong']}" stroke-width="1" />
  <text x="440" y="34" text-anchor="middle" fill="{p['dim']}" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="9.8" letter-spacing="1.4">KHUSHVINDAR SINGH CHOUDHARY · NST PUNE · 2026</text>
  <text x="440" y="48" text-anchor="middle" fill="{p['faint']}" font-family="Georgia, 'Times New Roman', serif" font-style="italic" font-size="11">Crafted in monochrome obsidian &amp; warm bone.</text>
</svg>
"""


def main():
    for num, title, right in SECTIONS:
        for suffix, pal in (("dark", DARK), ("light", LIGHT)):
            with open(os.path.join(ASSETS, f"section-{num}-{suffix}.svg"), "w", encoding="utf-8") as f:
                f.write(render_section(num, title, right, pal, suffix))

    for slug, idx, cat, title, l1, l2, tags, url_label in PROJECTS:
        for suffix, pal in (("dark", DARK), ("light", LIGHT)):
            with open(os.path.join(ASSETS, f"proj-{slug}-{suffix}.svg"), "w", encoding="utf-8") as f:
                f.write(render_project_card(slug, idx, cat, title, l1, l2, tags, url_label, pal, suffix))

    for suffix, pal in (("dark", DARK), ("light", LIGHT)):
        with open(os.path.join(ASSETS, f"stack-{suffix}.svg"), "w", encoding="utf-8") as f:
            f.write(render_stack(pal))
        with open(os.path.join(ASSETS, f"footer-{suffix}.svg"), "w", encoding="utf-8") as f:
            f.write(render_footer(pal, suffix))

    print("Generated section dividers, 6 project card pairs, monochrome stack strips, and footer SVGs.")


if __name__ == "__main__":
    main()
