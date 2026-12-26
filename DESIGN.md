# DESIGN.md — Steam Release Atlas (Steam Library unslop edition)

Credit: crafted using the `unslop` process by Damir Sokolovsky (@heydamir), CC BY 4.0.

## Direction
- **Product:** Interactive Steam release time-series atlas analyzing 114,372 published PC games (2006 to 2025) for data visualization lecturers, classmates, and public Vercel viewers.
- **Character:** crisp, archival, game-store exact
- **World:** Steam's muted steel-slate library (`#171a21` / `#1e2833`) by default, paired with a crisp cool-paper light theme (`#f1f4f7` / `#ffffff`) for bright classroom projectors. No neon RGB, no purple gradients, no glowing cards.
- **Moments:** (1) the Hero Library Showcase pairing the live 240-month release horizon chart with four real Steam Store game capsules spanning 2006 to 2024 (`Garry's Mod`, `Terraria`, `PUBG`, `Black Myth: Wukong`); (2) the six quiet slate chart plates plus real Steam capsule thumbnails inside the Top Games table and clickable Heatmap Drilldown modal.
- **Signature:** classic Steam Blue (`#66c0f4` dark / `#146294` light) release-year tags and pin ticks, paired with Steam Positive Olive (`#9cd149` / `#33691e`) strictly for high review ratios (`>= 80%`) and `Gratis` price tags.

## Tokens
- **Dark (default, authentic Steam slate):** bg `#171a21`, header `#13161c`, card `#1e2833`, raised `#263445`, hairline `rgba(199,213,224,0.1)`, text `#e8edf2`, secondary `#b8c6d4`, muted `#8c9eb0`, accent `#66c0f4`, positive `#9cd149`, warning `#e0b05e`, negative/peak `#ec836b`.
- **Light (toggle):** bg `#f1f4f7`, header `#ffffff`, card `#ffffff`, raised `#e6edf3`, hairline `rgba(23,31,41,0.09)`, text `#171f29`, secondary `#3f4f5e`, muted `#536475`, accent `#146294`, positive `#33691e`, warning `#8a5314`, negative/peak `#b03524`.
- **Typography:** `Instrument Sans` (400/500/600) for clean Steam-store UI clarity, `IBM Plex Mono` (`tabular-nums`) for aligned numbers, dates, equations, prices, and axes.
- **Spacing & Radius:** strict 4px grid; nested radii (`panel 12px`, `card 10px`, `control 6px`, `tag/keycap 4px`).
- **Motion:** single curve `cubic-bezier(0.22, 1, 0.36, 1)`, color/background/border/opacity/transform only, honors `prefers-reduced-motion`.
