

def load_cache() -> dict[str, str]:
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def save_cache(cache: dict[str, str]):
    tmp = CACHE_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(CACHE_PATH)


def seed_cache_from_opening(cache: dict[str, str]) -> int:
    """Seed cache with the 20 banks already translated by translate_opening_vi.py."""
    import translate_opening_vi as tov

    opening_banks = [
        ("0816", tov.BANK_0816, "a027"),
        ("0216", tov.BANK_0216, "a027"),
        ("0246", tov.BANK_0246, "a027"),
        ("0439", tov.BANK_0439, "a027"),
        ("0538", tov.BANK_0538, "a027"),
        ("0537", tov.BANK_0537, "a027"),
        ("0442", tov.BANK_0442, "a027"),
        ("0444", tov.BANK_0444, "a027"),
        ("0435", tov.BANK_0435, "a027"),
        ("0194", tov.BANK_0194, "a027"),
        ("0043", tov.BANK_0043, "a027"),
        ("0717", tov.BANK_0717, "a027"),
        ("0220", tov.BANK_0220, "a027"),
        ("0221", tov.BANK_0221, "a027"),
        ("0010", tov.BANK_0010, "a027"),
        ("0038", tov.BANK_0038, "a027"),
        ("0293", tov.BANK_0293, "a027"),
        ("0295", tov.BANK_0295, "a027"),
        ("0201", tov.BANK_0201, "a027"),
        ("0003", tov.BATTLE_0003, "battle_string"),
    ]
    cfg = tm.load_config()
    added = 0
    for bnum, trans, narc_sub in opening_banks:
        bak_path = BACKUP_DIR / narc_sub / f"{bnum}.json"
        cur_path = BANKS_DIR / narc_sub / f"{bnum}.json"
        if not bak_path.exists() or not cur_path.exists():
            continue
        bak = json.loads(bak_path.read_text(encoding="utf-8"))
        cur = json.loads(cur_path.read_text(encoding="utf-8"))
        bcat = qa.bank_category(bak, cfg)
        scats = qa.string_categories(bak, cfg)
        cur_map = {e["id"]: e["en"] for e in cur["strings"]}
        for e in bak["strings"]:
            sid = e["id"]
            if sid in trans and e.get("en"):
                c = e.get("category") or scats.get(sid) or bcat
                key = normalize_en_for_llm(e["en"], c)
                if key not in cache and cur_map.get(sid):
                    cache[key] = cur_map[sid]
                    added += 1
    return added


def get_handcrafted_ids() -> dict[str, set[int]]:
    import translate_opening_vi as tov

    return {
        "a027/0816": set(tov.BANK_0816.keys()),
        "a027/0216": set(tov.BANK_0216.keys()),
        "a027/0246": set(tov.BANK_0246.keys()),
        "a027/0439": set(tov.BANK_0439.keys()),
        "a027/0538": set(tov.BANK_0538.keys()),
        "a027/0537": set(tov.BANK_0537.keys()),
        "a027/0442": set(tov.BANK_0442.keys()),
        "a027/0444": set(tov.BANK_0444.keys()),
        "a027/0435": set(tov.BANK_0435.keys()),
        "a027/0194": set(tov.BANK_0194.keys()),
        "a027/0043": set(tov.BANK_0043.keys()),
        "a027/0717": set(tov.BANK_0717.keys()),
        "a027/0220": set(tov.BANK_0220.keys()),
        "a027/0221": set(tov.BANK_0221.keys()),
        "a027/0010": set(tov.BANK_0010.keys()),
        "a027/0038": set(tov.BANK_0038.keys()),
        "a027/0293": set(tov.BANK_0293.keys()),
        "a027/0295": set(tov.BANK_0295.keys()),
        "a027/0201": set(tov.BANK_0201.keys()),
        "battle_string/0003": set(tov.BATTLE_0003.keys()),
    }


def extract_json_dict(raw_text: str) -> dict[str, str]:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return {str(k): str(v) for k, v in obj.items() if isinstance(v, str)}
    except Exception:
        pass
    m_obj = re.search(r"\{[\s\S]*\}", text)
    if m_obj:
        try:
            obj = json.loads(m_obj.group(0))
            if isinstance(obj, dict):
                return {str(k): str(v) for k, v in obj.items() if isinstance(v, str)}
        except Exception:
            pass
    # Regex fallback for partial JSON lines: "0": "..."
    out = {}
    for m_line in re.finditer(r'"(\d+)"\s*:\s*"((?:[^"\\]|\\.)*)"', text):
        k = m_line.group(1)
        try:
            v = json.loads(f'"{m_line.group(2)}"')
            out[k] = v
        except Exception:
            pass
    return out


_QUOTA_EXHAUSTED = False


def call_agentrouter_batch(
    items: list[str],
    url: str,
    api_key: str,
    model: str,
    retries: int = 3,
) -> dict[str, str]:
    global _QUOTA_EXHAUSTED
    if _QUOTA_EXHAUSTED:
        return {}
    payload_map = {str(i): s for i, s in enumerate(items)}
    user_msg = json.dumps(payload_map, ensure_ascii=False)
    headers = {
        "Authorization": f"Bearer {api_key}",
        "User-Agent": "RooCode/0.15.0",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        "temperature": 0.2,
    }
    body = json.dumps(payload).encode("utf-8")

    for attempt in range(retries):
        if _QUOTA_EXHAUSTED:
            return {}
        try:
            req = urllib.request.Request(url, data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=65) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))
            content = resp_data["choices"][0]["message"]["content"]
            parsed = extract_json_dict(content)
            result = {}
            for i, orig_str in enumerate(items):
                val = parsed.get(str(i))
                if val and val.strip():
                    result[orig_str] = val.strip()
            if len(result) >= len(items) * 0.7:
                return result
        except urllib.error.HTTPError as e:
            if e.code in (402, 401):
                if not _QUOTA_EXHAUSTED:
                    print(f"  [QUOTA] AgentRouter returned HTTP {e.code} ({e.reason}) — stopping API calls for Sub-agent fallback.", file=sys.stderr)
                _QUOTA_EXHAUSTED = True
                return {}
            if attempt == retries - 1:
                print(f"  [WARN] Batch failed after {retries} attempts ({model}): {e}", file=sys.stderr)
            time.sleep(1.5 * (attempt + 1))
        except Exception as e:
            if attempt == retries - 1:
                print(f"  [WARN] Batch failed after {retries} attempts ({model}): {e}", file=sys.stderr)
            time.sleep(1.5 * (attempt + 1))

    # If batch of >10 items failed and quota is not exhausted, split in half once
    if not _QUOTA_EXHAUSTED and len(items) > 10:
        mid = len(items) // 2
        r1 = call_agentrouter_batch(items[:mid], url, api_key, model, retries=2)
        r2 = call_agentrouter_batch(items[mid:], url, api_key, model, retries=2)
        return {**r1, **r2}
    return {}


def collect_target_banks(phases: list[str]) -> list[str]:
    po = json.loads(PLAY_ORDER_PATH.read_text(encoding="utf-8"))
    cfg = tm.load_config()
    passthrough = set(cfg.get("passthrough_banks", {}).keys())
    target_set = set(phases)
    banks = []
    for b in po["banks"]:
        bname = b["bank"]
        if bname in passthrough:
            continue
        if b.get("category") in SKIP_BANK_CATEGORIES:
            continue
        ph = b.get("phase", "")
        tr = b.get("tier", "")
        if "all" in target_set or ph in target_set or f"{ph}:{tr}" in target_set or bname in target_set:
            banks.append(bname)
    return banks


def apply_translations_to_banks(bank_names: list[str], cache: dict[str, str]) -> tuple[int, int]:
    """Apply cached translations to all specified banks, formatting and validating every string."""
    cfg = tm.load_config()
    fset = tm.font_set()
    charmaps = [
        str(TOOLS_DIR / "charmap_en.tsv"),
        str(TOOLS_DIR / "charmaps" / "charmap_zh_xzonn_gen4.tsv"),
    ]
    cm_en = m.Charmap.load(charmaps)
    handcrafted = get_handcrafted_ids()

    banks_updated = 0
    strings_updated = 0

    for bname in bank_names:
        bak_path = BACKUP_DIR / f"{bname}.json"
        dst_path = BANKS_DIR / f"{bname}.json"
        if not bak_path.exists():
            continue

        bak_data = json.loads(bak_path.read_text(encoding="utf-8"))
        cur_data = json.loads(dst_path.read_text(encoding="utf-8")) if dst_path.exists() else bak_data
        cur_by_id = {e["id"]: e for e in cur_data.get("strings", [])}

        hyd_bak, _ = zh_redact.hydrate(bak_data, qa.EXTRACT_DIR)
        zh_by_id = {e["id"]: e["zh"] for e in hyd_bak.get("strings", [])}

        bcat = qa.bank_category(bak_data, cfg)
        scats = qa.string_categories(bak_data, cfg)
        hc_ids = handcrafted.get(bname, set())

        changed = False
        for entry in bak_data.get("strings", []):
            sid = entry["id"]
            if sid in hc_ids and sid in cur_by_id:
                # Preserve handcrafted translation from translate_opening_vi.py
                entry["en"] = cur_by_id[sid]["en"]
                entry["origin"] = cur_by_id[sid].get("origin", "agent")
                continue

            en_orig = entry.get("en") or ""
            zh_orig = zh_by_id.get(sid) or entry.get("zh") or ""
            if not en_orig.strip() or entry.get("origin") == "copy" or not ws.needs_translation(zh_orig):
                continue

            catname = entry.get("category") or scats.get(sid) or bcat
            cat = cfg["categories"][catname]
            llm_key = normalize_en_for_llm(en_orig, catname)
            vi_raw = cache.get(llm_key) or cache.get(en_orig)
            if not vi_raw:
                continue

            vi_formatted = format_and_wrap_vi(
                vi_raw, en_orig, zh_orig, catname, cat, cfg, bak_data["narc"], fset, cm_en
            )
            if vi_formatted != en_orig:
                entry["en"] = vi_formatted
                entry["origin"] = "agent"
                strings_updated += 1
                changed = True

        if changed or bname in handcrafted:
            ws.save_json(dst_path, bak_data)
            banks_updated += 1

    return banks_updated, strings_updated


def translate_phases(phases: list[str], batch_size: int = 35, workers: int = 24):
    url, api_key, model = load_env_key()
    cache = load_cache()
    seeded = seed_cache_from_opening(cache)
    if seeded:
        save_cache(cache)
        print(f"Seeded {seeded} strings from translate_opening_vi.py into cache (total cache: {len(cache)}).")

    cfg = tm.load_config()
    bank_names = collect_target_banks(phases)
    print(f"Target phases {phases}: {len(bank_names)} banks selected.")

    handcrafted = get_handcrafted_ids()
    todo_keys = []
    seen_keys = set()

    for bname in bank_names:
        if bname in HANDCRAFTED_FULL_BANKS:
            continue
        bak_path = BACKUP_DIR / f"{bname}.json"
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
            llm_key = normalize_en_for_llm(en_orig, catname)
            if llm_key not in cache and en_orig not in cache and llm_key not in seen_keys:
                seen_keys.add(llm_key)
                todo_keys.append(llm_key)

    print(f"Unique strings needing LLM translation: {len(todo_keys)} (already cached: {len(cache)})")

    if todo_keys:
        batches = [todo_keys[i : i + batch_size] for i in range(0, len(todo_keys), batch_size)]
        total_batches = len(batches)
        print(f"Dispatching {total_batches} batches (batch_size={batch_size}, workers={workers}) to {model}...")

        lock = threading.Lock()
        completed_batches = 0
        translated_count = 0
        t0 = time.time()

        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            future_to_idx = {
                ex.submit(call_agentrouter_batch, b, url, api_key, model): idx
                for idx, b in enumerate(batches)
            }
            for fut in concurrent.futures.as_completed(future_to_idx):
                res = fut.result()
                with lock:
                    cache.update(res)
                    completed_batches += 1
                    translated_count += len(res)
                    if completed_batches % 15 == 0 or completed_batches == total_batches:
                        save_cache(cache)
                        elapsed = time.time() - t0
                        rate = translated_count / max(elapsed, 0.1)
                        print(
                            f"  [{completed_batches}/{total_batches} batches] "
                            f"+{translated_count}/{len(todo_keys)} strings "
                            f"({rate:.1f} str/s, elapsed {elapsed:.1f}s)",
                            flush=True,
                        )

    print("Applying translations and running layout/tag formatter across all playable banks...")
    all_playable_banks = collect_target_banks(
        ["kanto_early", "kanto_mid", "kanto_late", "early_std", "battle", "early_desc", "nonmap", "johto"]
    )
    b_upd, s_upd = apply_translations_to_banks(all_playable_banks, cache)
    print(f"Updated {b_upd} banks ({s_upd} strings formatted & verified).")


def build_full_vi_rom():
    """Inject all workspace banks into the test ROM and copy to /Users/zephiel/Downloads/Pokemons/."""
    import struct
    import ndspy.code
    import trainer_display

    rom_path = WORK_DIR / "rom" / "origin_hg_v4.0.3_vi_test.nds"
    en_rc8_path = WORK_DIR / "rom" / "origin_hg_v4.0.3_en_rc8.nds"
    if en_rc8_path.exists():
        shutil.copy2(en_rc8_path, rom_path)

    # Ensure fonts and YES/NO graphics are patched in rom_path
    import vn_locale
    us_path = WORK_DIR / "rom" / "Pokemon - HeartGold Version (USA).nds"
    vn_locale.patch_rom_fonts(rom_path, us_path)
    rom = m.load_rom(rom_path)

    charmaps = [
        str(TOOLS_DIR / "charmap_en.tsv"),
        str(TOOLS_DIR / "charmaps" / "charmap_zh_xzonn_gen4.tsv"),
    ]
    cm = m.Charmap.load(charmaps)
    cfg = tm.load_config()

    narc_paths = {
        "a027": m.MSG_NARC_PATH,
        "battle_string": "battle/string/battle_string.narc",
    }
    narcs = {k: m.Narc.parse(m.get_file(rom, p)) for k, p in narc_paths.items()}

    total_strings_patched = 0
    total_banks_patched = 0
    fallback_count = 0

    for narc_sub, narc in narcs.items():
        sub_dir = BANKS_DIR / narc_sub
        for ws_path in sorted(sub_dir.glob("[0-9]*.json")):
            bank_no = int(ws_path.stem)
            if bank_no >= len(narc.files):
                continue
            ws_data = json.loads(ws_path.read_text(encoding="utf-8"))
            cspec = tm.compressed_spec(narc_sub, bank_no)
            ws_map = {e["id"]: e["en"] for e in ws_data.get("strings", []) if e.get("en") is not None}

            try:
                bank_obj = m.bank_to_json(bank_no, narc.files[bank_no], cm)
            except Exception:
                continue
            if "strings" not in bank_obj:
                continue

            changed = False
            for s_entry in bank_obj["strings"]:
                sid = s_entry["id"]
                if sid not in ws_map:
                    continue
                new_text = ws_map[sid]
                try:
                    if cspec is not None:
                        if narc_sub == "a027" and bank_no == 719:
                            new_text = trainer_display.stored_text(sid, new_text, {})
                        new_text = m.stored_name_text(
                            new_text,
                            cm,
                            compress=sid not in cspec["raw_ids"],
                            max_units=cspec["max_units"],
                        )
                    m.encode_text(new_text, cm)
                    if s_entry["text"] != new_text:
                        s_entry["text"] = new_text
                        s_entry.pop("raw_hex", None)
                        changed = True
                        total_strings_patched += 1
                except Exception:
                    fallback_count += 1

            if changed:
                narc.files[bank_no] = m.json_to_bank(bank_obj, cm)
                total_banks_patched += 1

    # Pad a/0/2/7 and battle_string.narc to fixed target sizes (matching the savestate FAT layout)
    # so that none of the 270 subsequent NARC/overlay files in the ROM ever shift byte offsets!
    target_narc_sizes = {
        "a027": 8767050,
        "battle_string": 268040,
    }
    for k, p in narc_paths.items():
        built = narcs[k].build()
        target_sz = target_narc_sizes.get(k, 0)
        if k == "a027" and target_sz and len(built) > target_sz:
            # Reclaim excess bytes from unused Platinum (798), SoulSilver (792), and foreign Pokédex banks (796, 794, 795)
            for unused_bno in (798, 792, 796, 794, 795):
                if len(built) <= target_sz:
                    break
                b_obj = m.bank_to_json(unused_bno, narcs[k].files[unused_bno], cm)
                for s_entry in b_obj.get("strings", []):
                    s_entry["text"] = " "
                    s_entry.pop("raw_hex", None)
                narcs[k].files[unused_bno] = m.json_to_bank(b_obj, cm)
                built = narcs[k].build()
        if target_sz and len(built) < target_sz:
            built = built + b"\xFF" * (target_sz - len(built))
        m.set_file(rom, p, built)

    # Patch the 3 outfit chooser labels in overlay 58 (+0x7E0, +0x7F2, +0x804)
    ovs = ndspy.code.loadOverlayTable(rom.arm9OverlayTable, lambda i, f: bytes(rom.files[f]))
    fid58 = ovs[58].fileID
    ov58 = bytearray(rom.files[fid58])
    for off, label in ((0x7E0, "Bộ đồ 1"), (0x7F2, "Bộ đồ 3"), (0x804, "Bộ đồ 2")):
        units = m.encode_text(label, cm)
        padded = units + [0xFFFF] * (9 - len(units))
        ov58[off : off + 18] = struct.pack("<9H", *padded)
    rom.files[fid58] = bytes(ov58)

    # Widen Summary Screen Ability Description window (Table 0x103B92 [7] at 0x103BCA)
    # from width = 17 tiles (0x11 = 136px) to 18 tiles (0x12 = 144px) to match the white box
    arm9_ba = bytearray(rom.arm9)
    if arm9_ba[0x103BCA : 0x103BCE] == b"\x01\x01\x13\x11":
        arm9_ba[0x103BCD] = 0x12
        rom.arm9 = bytes(arm9_ba)

    rom.saveToFile(str(rom_path))
    user_rom_path = Path("/Users/zephiel/Downloads/Pokemons/Origin_HeartGold_v4.0.3_VI_test.nds")
    if rom_path.resolve() != user_rom_path.resolve():
        shutil.copy2(rom_path, user_rom_path)
    print(
        f"Saved full Vietnamese ROM to {user_rom_path} "
        f"({total_banks_patched} banks, {total_strings_patched} strings updated, {fallback_count} fallbacks)."
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--phases",
        default="kanto_early,early_std,early_desc",
        help="Comma-separated phases from play_order.json, or 'all'",
    )
    ap.add_argument("--batch-size", type=int, default=35)
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--build-only", action="store_true")
    args = ap.parse_args()

    if not args.build_only:
        phases = [p.strip() for p in args.phases.split(",") if p.strip()]
        translate_phases(phases, batch_size=args.batch_size, workers=args.workers)
    build_full_vi_rom()


if __name__ == "__main__":
    main()
