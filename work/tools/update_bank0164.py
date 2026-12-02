#!/usr/bin/env python3
"""
Translate and update Debug Pokémon Creator / Editor (Bank 0164) into Vietnamese.
"""

import json
from pathlib import Path
import sys

sys.path.append("work/tools")
import msgtool as m

LABELS_MAP = {
    54: "Loài",
    55: "Cấp độ",
    56: "Kinh nghiệm",
    57: "ID",
    58: "PID (Shiny)",
    59: "Giới tính",
    60: "Tính cách",
    61: "Chiêu 1",
    62: "Chiêu 2",
    63: "Chiêu 3",
    64: "Chiêu 4",
    65: "Vật phẩm giữ",
    66: "Đặc tính",
    67: "IV HP",
    68: "EV HP",
    69: "IV Công",
    70: "EV Công",
    71: "IV Thủ",
    72: "EV Thủ",
    73: "IV Tốc độ",
    74: "EV Tốc độ",
    75: "IV SpAtk",
    76: "EV SpAtk",
    77: "IV SpDef",
    78: "EV SpDef",
    79: "Độ ngầu",
    80: "Độ đẹp",
    81: "Độ dễ thương",
    82: "Độ thông minh",
    83: "Độ dũng mãnh",
    84: "Độ bóng lông",
    85: "Thân mật",
    86: "Pokérus",
    87: "Trứng",
    88: "Trạng thái",
    89: "HP",
    90: "Atk",
    91: "Def",
    92: "Speed",
    93: "SpAtk",
    94: "SpDef",
    95: "Gặp định mệnh",
    96: "Địa điểm 1",
    97: "Cấp lúc bắt",
    98: "Bản game gốc",
    99: "Bóng đã bắt",
    100: "Ngôn ngữ",
    101: "Dạng Form",
    102: "Địa điểm 2",
    103: "Năm",
    104: "Tháng",
    105: "Ngày",
    106: "Biệt danh",
    107: "Bình thường",
    108: "Ngủ",
    109: "Trúng độc",
    110: "Bỏng",
    111: "Đóng băng",
    112: "Tê liệt",
    113: "Kịch độc",
    114: "Không",
    118: "BẬT",
    119: "TẮT",
    127: "Đã thêm Pokémon vào đội hình!",
    128: "Đã chuyển Pokémon vào PC Box!",
    129: "Tạo Pokémon{NEWLINE}L/R: Đổi trang  START: Thêm",
    130: "Tạo Pokémon 1",
    131: "Trứng",
    132: "Đã dùng chiêu thử nghiệm!",
    133: "Diamond",
    134: "Pearl",
    135: "Emerald",
    136: "Sapphire",
    139: "ID hiện tại:",
    140: "ID mới:",
    142: "A: Xác nhận",
    143: "B: Hủy"
}

def main():
    cm = m.Charmap.load([Path("work/tools/charmap_en.tsv")])
    for sid, text in LABELS_MAP.items():
        m.encode_text(text, cm)
    print("All Bank 0164 strings verified with charmap!")

    json_path = Path("work/translate/banks/a027/0164.json")
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)

    updated = 0
    for s in data["strings"]:
        sid = s["id"]
        if sid in LABELS_MAP:
            s["en"] = LABELS_MAP[sid]
            updated += 1

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Updated {updated} strings in {json_path}")

if __name__ == "__main__":
    main()
