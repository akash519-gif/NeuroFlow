# Getting real images from Figma into `neuroflow_app`

## Why the app shows wrong graphics

1. **`assets/images/*.png`** may be **placeholders** (simple gradients) generated so the layout works offline.
2. **`FigmaLayerImage`** tries those files first, then falls back to **`figma.com/api/mcp/asset/...`** URLs. Those URLs **expire** and often **fail to decode** on the Android emulator.
3. **Cursor Figma MCP** can be **rate-limited** on some plans (`get_design_context` / `get_screenshot` blocked even when `whoami` works).

So the **supported** way to get correct art is: **export PNGs from your file** (REST script or manual in Figma), then drop them into `neuroflow_app/assets/images/` using the names below. The Flutter screens are already wired to those paths.

**Design file:** [NeuroFlow — Figma](https://www.figma.com/design/cFfhcZuI9JoDtY9hDyuLNE/Untitled?node-id=43-5634)

## Option A — REST export (recommended)

1. Figma → **Settings** → **Security** → **Personal access tokens** → create a token (`figd_...`).
2. PowerShell (repo root):

```powershell
$env:FIGMA_ACCESS_TOKEN = "figd_xxxxxxxx"
python scripts\figma_export_neuroflow_assets.py discover
python scripts\figma_export_neuroflow_assets.py export
```

3. **`discover`** writes `scripts/figma_neuroflow_discovered.json` (layers with **bitmap fills** and **frames/components** under scoped pages — vectors can be rasterized).
4. The repo includes a pre-filled **`scripts/figma_neuroflow_asset_map.json`** for file `cFfhcZuI9JoDtY9hDyuLNE`. If **`export`** still misses files (your frames moved), edit that JSON or create overrides:

```json
{
  "card_om_hero.png": "12:3456",
  "card_om_badge.png": "12:3457"
}
```

Use **node ids** from the discover JSON or from Figma: **right‑click** a layer → **Copy link** → `node-id=12-3456` → use `12:3456` in the map.

Optional env:

- **`FIGMA_SCOPE_NODE_IDS`** — comma‑separated frame ids to scan (if your home/timer frames moved).
- **`FIGMA_FILE_KEY`** — only if the file key changes.

## Option B — Manual export in Figma (no token)

For each asset, select the **frame or image layer** that should appear in the app, then in the right panel **Export** → **PNG** @ **2x** → save into `neuroflow_app/assets/images/` with the exact filename:

| File | Used on |
|------|--------|
| `splash_logo.png` | Splash intro |
| `splash4_logo.png` | Splash welcome |
| `icon_play.png` | Preview button icon |
| `card_om_hero.png`, `card_om_badge.png` | Om card |
| `card_radha_hero.png`, `card_radha_badge.png` | Radha card |
| `card_ram_hero.png`, `card_ram_badge.png` | Ram card |
| `nav_logo.png`, `connected_symbol.png`, `arrow_right.png` | Home header / cards |
| `timer_ring_outer.png`, `timer_ring_inner.png`, `timer_logo_small.png`, `timer_play_header.png` | Meditation timer |
| `meditation_lotus_glow.png` | Figma **Frame 1000003826** — footer lotus on **meditation timer** + **meditation setup** |

Then run **`flutter pub get`** (if needed) and **`flutter run`** again.

## Option C — MCP (when your seat allows)

When **`get_design_context`** / **`get_screenshot`** are not rate‑limited, the agent can pull URLs and save PNGs. If you see a “tool call limit” error, use A or B above.
