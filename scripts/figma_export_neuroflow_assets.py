#!/usr/bin/env python3
"""
Export PNGs from the NeuroFlow Figma file into neuroflow_app/assets/images/.

MCP note: Figma MCP whoami may work while get_design_context / get_screenshot are
rate-limited on some seats. This script uses the REST API instead.

Setup:
  1. Figma → Settings → Security → Generate personal access token
  2. PowerShell:  $env:FIGMA_ACCESS_TOKEN = "figd_..."
  3. Discover image layers (optional):  python scripts/figma_export_neuroflow_assets.py discover
  4. Export:  python scripts/figma_export_neuroflow_assets.py export

Manual overrides (if heuristics pick wrong layers):
  Create scripts/figma_neuroflow_asset_map.json mapping filename -> node id, e.g.
  {"splash_logo.png": "43:5400", "card_om_hero.png": "39:2901"}

Design file:
  https://www.figma.com/design/cFfhcZuI9JoDtY9hDyuLNE/Untitled?node-id=43-5634
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_FILE_KEY = "cFfhcZuI9JoDtY9hDyuLNE"
# Frames: home list, timer, splashes, flow, meditation setup (41:4910 from design).
DEFAULT_SCOPE_NODE_IDS = [
    "39:2801",
    "41:4911",
    "41:4910",
    "43:5331",
    "43:5370",
    "43:5634",
]


def _file_key() -> str:
    return os.environ.get("FIGMA_FILE_KEY") or DEFAULT_FILE_KEY


def _scope_node_ids() -> list[str]:
    raw = os.environ.get("FIGMA_SCOPE_NODE_IDS", "").strip()
    if raw:
        return [x.strip() for x in raw.split(",") if x.strip()]
    return list(DEFAULT_SCOPE_NODE_IDS)

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "neuroflow_app" / "assets" / "images"
MANUAL_MAP_PATH = Path(__file__).resolve().parent / "figma_neuroflow_asset_map.json"

# Pre-filled for file cFfhcZuI9JoDtY9hDyuLNE (UX + Meditation frames). Override via
# figma_neuroflow_asset_map.json or discover output if your file diverges.
#
# PRD (Oum Headband): timer lotus by state — verify tints in Figma before shipping.
#   meditation_lotus_setup_white / wandering / relaxed / deep align to setup + §3.6.
#   setup_graph_wave = static “Screen Graph” in Meditation Setup. report_hero_lotus = Report.
DEFAULT_ASSET_NODE_MAP: dict[str, str] = {
    "splash_logo.png": "43:5346",
    "splash4_logo.png": "43:5386",
    "icon_play.png": "43:5393",
    "card_om_hero.png": "39:2831",
    "card_om_badge.png": "39:2832",
    "card_radha_hero.png": "39:2860",
    "card_radha_badge.png": "39:2861",
    "card_ram_hero.png": "39:2845",
    "card_ram_badge.png": "39:2857",
    "nav_logo.png": "39:2816",
    "connected_symbol.png": "41:4940",
    "arrow_right.png": "119:881",
    "timer_ring_outer.png": "41:4950",
    "timer_ring_inner.png": "41:4952",
    "timer_logo_small.png": "41:5242",
    "timer_play_header.png": "43:5394",
    # Glowing lotus — Figma frame "Frame 1000003826" (timer + meditation setup footer).
    "meditation_lotus_glow.png": "41:5241",
    "meditation_lotus_setup_white.png": "41:4772",
    "meditation_lotus_wandering.png": "41:4948",
    "meditation_lotus_relaxed.png": "41:5124",
    "meditation_lotus_deep.png": "41:5183",
    "setup_graph_wave.png": "139:1368",
    "report_hero_lotus.png": "43:5456",
}

TARGET_FILENAMES = [
    "splash_logo.png",
    "splash4_logo.png",
    "icon_play.png",
    "card_om_hero.png",
    "card_om_badge.png",
    "card_radha_hero.png",
    "card_radha_badge.png",
    "card_ram_hero.png",
    "card_ram_badge.png",
    "nav_logo.png",
    "connected_symbol.png",
    "arrow_right.png",
    "timer_ring_outer.png",
    "timer_ring_inner.png",
    "timer_logo_small.png",
    "timer_play_header.png",
    "meditation_lotus_glow.png",
    "meditation_lotus_setup_white.png",
    "meditation_lotus_wandering.png",
    "meditation_lotus_relaxed.png",
    "meditation_lotus_deep.png",
    "setup_graph_wave.png",
    "report_hero_lotus.png",
]


def _token() -> str:
    t = os.environ.get("FIGMA_ACCESS_TOKEN") or os.environ.get("FIGMA_TOKEN")
    if not t:
        print(
            "Set FIGMA_ACCESS_TOKEN (Figma Settings - Security - personal access tokens).",
            file=sys.stderr,
        )
        sys.exit(1)
    return t


def _api_get(url: str, token: str) -> dict:
    req = urllib.request.Request(
        url, headers={"X-Figma-Token": token}, method="GET"
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"HTTP {e.code} {url}\n{body}", file=sys.stderr)
        sys.exit(1)


def _area(node: dict) -> float:
    box = node.get("absoluteBoundingBox") or {}
    w = float(box.get("width") or 0)
    h = float(box.get("height") or 0)
    return w * h


def _has_image_fill(node: dict) -> bool:
    fills = node.get("fills")
    if not isinstance(fills, list):
        return False
    return any(isinstance(f, dict) and f.get("type") == "IMAGE" for f in fills)


def _walk(node: dict, ancestors: list[str], out: list[dict]) -> None:
    name = str(node.get("name") or "")
    nid = str(node.get("id") or "")
    path = " / ".join(ancestors + [name])
    if _has_image_fill(node) and nid:
        out.append(
            {
                "id": nid,
                "name": name,
                "path": path,
                "area": _area(node),
            }
        )
    for ch in node.get("children") or []:
        if isinstance(ch, dict):
            _walk(ch, ancestors + [name], out)


def _walk_raster_candidates(
    node: dict, ancestors: list[str], out: list[dict], *, min_area: float
) -> None:
    """Frames/components/groups — Figma /images API can rasterize these (not only bitmap fills)."""
    name = str(node.get("name") or "")
    nid = str(node.get("id") or "")
    typ = str(node.get("type") or "")
    parts = ancestors + [name]
    path = " / ".join(parts)
    ar = _area(node)
    if nid and ar >= min_area and typ in ("FRAME", "COMPONENT", "INSTANCE", "GROUP"):
        out.append(
            {
                "id": nid,
                "name": name,
                "type": typ,
                "path": path,
                "area": ar,
                "kind": "vector_frame",
            }
        )
    for ch in node.get("children") or []:
        if isinstance(ch, dict):
            _walk_raster_candidates(ch, parts, out, min_area=min_area)


def fetch_export_candidates(token: str) -> list[dict]:
    fk = _file_key()
    scope = _scope_node_ids()
    ids = ",".join(scope)
    url = f"https://api.figma.com/v1/files/{fk}/nodes?ids={urllib.parse.quote(ids)}"
    data = _api_get(url, token)
    nodes = data.get("nodes") or {}
    by_id: dict[str, dict] = {}
    for sid in scope:
        entry = nodes.get(sid)
        if not entry:
            print(f"Warning: scope node {sid} not in API response (wrong id or no access).", file=sys.stderr)
            continue
        doc = entry.get("document")
        if not isinstance(doc, dict):
            continue
        fills: list[dict] = []
        _walk(doc, [], fills)
        for n in fills:
            n = dict(n)
            n["kind"] = "image_fill"
            by_id[n["id"]] = n
        frames: list[dict] = []
        _walk_raster_candidates(doc, [], frames, min_area=2500)
        for n in frames:
            if n["id"] not in by_id:
                by_id[n["id"]] = n
    return list(by_id.values())


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower()).strip()


def _load_manual_map() -> dict[str, str]:
    """Disk map overrides DEFAULT_ASSET_NODE_MAP for non-empty values."""
    merged = dict(DEFAULT_ASSET_NODE_MAP)
    if not MANUAL_MAP_PATH.is_file():
        return merged
    with open(MANUAL_MAP_PATH, encoding="utf-8") as f:
        raw = json.load(f)
    for k, v in raw.items():
        vs = str(v).strip() if v is not None else ""
        if vs and vs != "REPLACE_WITH_NODE_ID":
            merged[str(k)] = vs
    return merged


def _pick_manual(manual: dict[str, str], filename: str) -> str | None:
    if filename in manual and manual[filename]:
        return manual[filename]
    return None


def _best_match(
    nodes: list[dict],
    filename: str,
    *,
    path_needles: list[str] | None = None,
    name_needles: list[str] | None = None,
    path_exclude: list[str] | None = None,
    min_area: float = 0,
    max_area: float = float("inf"),
) -> dict | None:
    cands = []
    path_needles = path_needles or []
    name_needles = name_needles or []
    path_exclude = path_exclude or []
    for n in nodes:
        p = _norm(n["path"])
        nm = _norm(n["name"])
        if any(ex in p for ex in path_exclude):
            continue
        if min_area and n["area"] < min_area:
            continue
        if max_area != float("inf") and n["area"] > max_area:
            continue
        if path_needles and not all(x in p for x in path_needles):
            continue
        if name_needles and not all(x in nm for x in name_needles):
            continue
        cands.append(n)
    if not cands:
        return None
    # Prefer larger area for heroes, smaller for icons (caller tunes via min/max).
    return max(cands, key=lambda x: x["area"])


def _resolve_map(nodes: list[dict], manual: dict[str, str]) -> dict[str, str]:
    """filename -> node id"""
    m: dict[str, str] = {}
    used_ids: set[str] = set()

    def try_add(fn: str, node: dict | None) -> None:
        if fn in m or not node:
            return
        nid = node["id"]
        if nid in used_ids:
            return
        m[fn] = nid
        used_ids.add(nid)

    for fn in TARGET_FILENAMES:
        mid = _pick_manual(manual, fn)
        if mid:
            m[fn] = mid
            used_ids.add(mid)

    # Heuristics: layer *names/paths* rarely include raw node ids — use discover JSON to tune.
    try_add(
        "splash_logo.png",
        _best_match(nodes, "splash_logo", path_needles=["splash", "3"], min_area=400),
    )
    try_add(
        "splash4_logo.png",
        _best_match(nodes, "splash4", path_needles=["splash", "4"], min_area=400),
    )
    try_add(
        "icon_play.png",
        _best_match(nodes, "icon_play", path_needles=["preview"], max_area=12000),
    )
    try_add(
        "icon_play.png",
        _best_match(
            nodes,
            "icon_play",
            path_needles=[],
            name_needles=["play"],
            max_area=12000,
        ),
    )

    try_add(
        "card_om_hero.png",
        _best_match(nodes, "om hero", path_needles=["om"], min_area=12000),
    )
    try_add(
        "card_om_badge.png",
        _best_match(nodes, "om badge", path_needles=["om"], max_area=9000),
    )
    try_add(
        "card_radha_hero.png",
        _best_match(nodes, "radha hero", path_needles=["radha"], min_area=12000),
    )
    try_add(
        "card_radha_badge.png",
        _best_match(nodes, "radha badge", path_needles=["radha"], max_area=9000),
    )
    try_add(
        "card_ram_hero.png",
        _best_match(
            nodes,
            "ram hero",
            path_needles=["ram"],
            path_exclude=["radha"],
            min_area=12000,
        ),
    )
    try_add(
        "card_ram_badge.png",
        _best_match(
            nodes,
            "ram badge",
            path_needles=["ram"],
            path_exclude=["radha"],
            max_area=9000,
        ),
    )

    try_add(
        "nav_logo.png",
        _best_match(nodes, "nav", path_needles=["oum"], max_area=4000),
    )
    try_add(
        "nav_logo.png",
        _best_match(
            nodes,
            "nav",
            path_needles=[],
            name_needles=["logo"],
            max_area=4000,
        ),
    )
    try_add(
        "connected_symbol.png",
        _best_match(nodes, "connected", path_needles=["connect"], max_area=4000),
    )
    try_add(
        "arrow_right.png",
        _best_match(nodes, "arrow", path_needles=["arrow"], max_area=4000),
    )
    try_add(
        "arrow_right.png",
        _best_match(
            nodes,
            "arrow",
            path_needles=[],
            name_needles=["chevron"],
            max_area=4000,
        ),
    )

    try_add(
        "timer_ring_outer.png",
        _best_match(nodes, "ring outer", path_needles=["timer"], name_needles=["outer"], min_area=15000),
    )
    try_add(
        "timer_ring_inner.png",
        _best_match(nodes, "ring inner", path_needles=["timer"], name_needles=["inner"], min_area=8000),
    )
    try_add(
        "timer_logo_small.png",
        _best_match(nodes, "timer logo", path_needles=["timer"], max_area=6000),
    )
    try_add(
        "timer_play_header.png",
        _best_match(nodes, "timer play", path_needles=["timer"], max_area=4000),
    )

    return m


def _figma_image_urls(file_key: str, node_ids: list[str], token: str) -> dict[str, str]:
    out: dict[str, str] = {}
    chunk = 40
    for i in range(0, len(node_ids), chunk):
        part = node_ids[i : i + chunk]
        ids = ",".join(part)
        url = f"https://api.figma.com/v1/images/{file_key}?ids={urllib.parse.quote(ids)}&format=png&scale=2"
        data = _api_get(url, token)
        imgs = data.get("images") or {}
        for k, v in imgs.items():
            if v:
                out[k] = v
    return out


def _download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=120) as resp:
        dest.write_bytes(resp.read())


def cmd_discover(_a: argparse.Namespace) -> None:
    token = _token()
    nodes = fetch_export_candidates(token)
    nodes.sort(key=lambda x: x["path"])
    out_path = REPO_ROOT / "scripts" / "figma_neuroflow_discovered.json"
    payload = {
        "file_key": _file_key(),
        "scope_node_ids": _scope_node_ids(),
        "candidates": nodes,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    kinds = {}
    for n in nodes:
        kinds[n.get("kind", "?")] = kinds.get(n.get("kind", "?"), 0) + 1
    print(f"Wrote {out_path} ({len(nodes)} candidates, by kind: {kinds}).")
    print(f"If export misses files, copy node ids into {MANUAL_MAP_PATH}.")


def cmd_export(a: argparse.Namespace) -> None:
    token = _token()
    manual = _load_manual_map()
    nodes = fetch_export_candidates(token)
    mapping = _resolve_map(nodes, manual)

    missing = [fn for fn in TARGET_FILENAMES if fn not in mapping]
    if missing:
        print("Missing mapping for:", ", ".join(missing), file=sys.stderr)
        print(
            f"Run: python {Path(__file__).name} discover\n"
            f"Then create {MANUAL_MAP_PATH} with filename -> node id.",
            file=sys.stderr,
        )
        if not a.force:
            sys.exit(1)

    ids = list(mapping.values())
    urls = _figma_image_urls(_file_key(), ids, token)
    for fn, nid in mapping.items():
        u = urls.get(nid)
        if not u:
            print(f"No render URL for {fn} ({nid})", file=sys.stderr)
            continue
        dest = OUT_DIR / fn
        print(f"{fn} <- {nid}")
        _download(u, dest)
    print(f"Done. Files in {OUT_DIR}")


def main() -> None:
    p = argparse.ArgumentParser(description="Export NeuroFlow images from Figma")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("discover", help="List image layers under scoped frames to JSON")
    d.set_defaults(func=cmd_discover)
    e = sub.add_parser("export", help="Download PNGs into neuroflow_app/assets/images")
    e.add_argument(
        "--force",
        action="store_true",
        help="Export partial set even if some filenames are unmapped",
    )
    e.set_defaults(func=cmd_export)
    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
