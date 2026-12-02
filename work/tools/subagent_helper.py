#!/usr/bin/env python3
"""Helper script for Antigravity Sub-agents to translate Origin HeartGold shards with Pass-2 QA."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
WORK_DIR = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

import qa  # noqa: E402
import textmetrics as tm  # noqa: E402
import translate_all_vi as tv  # noqa: E402
import ws  # noqa: E402
import zh_redact  # noqa: E402

SHARDS_DIR = WORK_DIR / "translate" / "shards"


def build_shards(part_size: int = 100, parts_per_shard: int = 8):
    SHARDS_DIR.mkdir(parents=True, exist_ok=True)
    cache = tv.load_cache()
    cfg = tm.load_config()
    # Order phases so johto and phone_radio_tv come first, then side_features
    bank_names = tv.collect_target_banks(
        ["johto", "nonmap:phone_radio_tv", "nonmap:map_bank_unreferenced", "nonmap:side_features"]
    )
    handcrafted = tv.get_handcrafted_ids()

    todo_items = []
    seen_keys = set()

    for bname in bank_names:
        if bname in tv.HANDCRAFTED_FULL_BANKS:
            continue
        bak_path = tv.BACKUP_DIR / f"{bname}.json"
        if not bak_path.exists():
            continue
        bak_data = json.loads(bak_path.read_text(encoding="utf-8"))
        hyd_bak, _ = zh_redact.hydrate(bak_data, qa.EXTRACT_DIR)
        zh_by_id = {e["id"]: e["zh"] for e in hyd_bak.get("strings", [])}
        bcat = qa.bank_category(bak_data, cfg)
        scats = qa.string_categories(bak_data, cfg)
        hc_ids = handcrafted.get(bname, set())

        for entry in bak_data.get("strings", []):
            sid = entry["id"]
            if sid in hc_ids:
                continue
            en_orig = entry.get("en") or ""
            zh_orig = zh_by_id.get(sid) or entry.get("zh") or ""
            if not en_orig.strip() or entry.get("origin") == "copy" or not ws.needs_translation(zh_orig):
                continue
            catname = entry.get("category") or scats.get(sid) or bcat
            llm_key = tv.normalize_en_for_llm(en_orig, catname)
            if llm_key not in cache and en_orig not in cache and llm_key not in seen_keys:
                seen_keys.add(llm_key)
                todo_items.append(llm_key)

    parts = [todo_items[i : i + part_size] for i in range(0, len(todo_items), part_size)]
    shards = [parts[i : i + parts_per_shard] for i in range(0, len(parts), parts_per_shard)]

    manifest = {
        "total_strings": len(todo_items),
        "total_parts": len(parts),
        "total_shards": len(shards),
        "shards": {},
    }

    for s_idx, s_parts in enumerate(shards, start=1):
        s_name = f"shard_{s_idx:02d}"
        s_dir = SHARDS_DIR / s_name
        s_dir.mkdir(parents=True, exist_ok=True)
        part_files = []
        for p_idx, p_list in enumerate(s_parts, start=1):
            p_in = s_dir / f"part_{p_idx:02d}_in.json"
            payload = {str(i): txt for i, txt in enumerate(p_list)}
            p_in.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
            part_files.append(f"part_{p_idx:02d}")
        manifest["shards"][s_name] = {
            "parts": part_files,
            "string_count": sum(len(p) for p in s_parts),
        }

    (SHARDS_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"Built {len(shards)} shards ({len(parts)} parts, {len(todo_items)} unique strings) in {SHARDS_DIR}"
    )


def merge_shards_into_cache() -> int:
    cache = tv.load_cache()
    added = 0
    for s_dir in sorted(SHARDS_DIR.glob("shard_*")):
        for p_in in sorted(s_dir.glob("part_*_in.json")):
            p_out = p_in.with_name(p_in.name.replace("_in.json", "_out.json"))
            if not p_out.exists():
                continue
            try:
                in_map = json.loads(p_in.read_text(encoding="utf-8"))
                out_map = json.loads(p_out.read_text(encoding="utf-8"))
            except Exception as e:
                print(f"[WARN] Could not parse {p_out}: {e}")
                continue
            for k, en_str in in_map.items():
                vi_str = out_map.get(str(k))
                if isinstance(vi_str, str) and vi_str.strip():
                    cache[en_str] = vi_str.strip()
                    added += 1
    if added:
        tv.save_cache(cache)
    print(f"Merged {added} translated strings from shards into vi_cache.json (total cache: {len(cache)}).")
    return added


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        build_shards()
    elif cmd == "merge":
        merge_shards_into_cache()
