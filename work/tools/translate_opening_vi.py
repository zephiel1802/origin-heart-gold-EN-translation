#!/usr/bin/env python3
"""Translate the opening banks of Origin HeartGold into Vietnamese and verify QA."""

from __future__ import annotations
import json
from pathlib import Path
import sys

TOOLS_DIR = Path(__file__).resolve().parent
WORK_DIR = TOOLS_DIR.parent
BANKS_DIR = WORK_DIR / "translate" / "banks" / "a027"
BACKUP_DIR = WORK_DIR / "translate" / "banks_en_backup" / "a027"

sys.path.insert(0, str(TOOLS_DIR))
import qa


# ---------------------------------------------------------------------------
# 1. Bank 0816: Startup Disclaimer & Credits Screen (9 strings, 8-line panels)
# ---------------------------------------------------------------------------
BANK_0816 = {
    0: (
        "Chào mừng đến thế giới Pokémon!{NEWLINE}"
        "Trước khi bắt đầu chơi,{NEWLINE}"
        "vui lòng đọc kỹ lưu ý sau đây.{NEWLINE}"
        "{NEWLINE}"
        "Bản gốc bởi {VAR:FF00:1}Yannanfei TB{VAR:FF00:0}.{NEWLINE}"
        "Đây là tác phẩm phi lợi nhuận{NEWLINE}"
        "do người hâm mộ thực hiện.{NEWLINE}"
        "Cấm dùng vì mục đích thương mại!"
    ),
    1: (
        "Một số cơ chế trong bản này{NEWLINE}"
        "khác với các bản chính thức.{NEWLINE}"
        "{NEWLINE}"
        "Xin đừng đem các thiết lập{NEWLINE}"
        "không chính thức này đi bàn{NEWLINE}"
        "ngoài cộng đồng chơi bản mod{NEWLINE}"
        "khi chưa tìm hiểu kỹ, để tránh{NEWLINE}"
        "gây tranh cãi không đáng có!"
    ),
    2: (
        "Trò chơi hoàn toàn miễn phí!{NEWLINE}"
        "Vui lòng ghi nguồn khi chia sẻ!{NEWLINE}"
        "{NEWLINE}"
        "Sửa file lưu bằng {VAR:FF00:1}save editor{VAR:FF00:0}{NEWLINE}"
        "trên trang web của nhóm.{NEWLINE}"
        "{NEWLINE}"
        "Trang chủ & Hướng dẫn:{NEWLINE}"
        "originheartgold.github.io"
    ),
    3: (
        "Tác giả v4.0: {VAR:FF00:1}Alex{VAR:FF00:0}{NEWLINE}"
        "Đặc biệt cảm ơn:{NEWLINE}"
        "Yannanfei TB (tác giả Origin{NEWLINE}"
        "HeartGold nguyên bản){NEWLINE}"
        "Genggenggenggenggui-jiang{NEWLINE}"
        "Ye Shifu, Guagua{NEWLINE}"
        "kakapipi/Shishio (Bản tiếng Anh){NEWLINE}"
        "Việt hóa: Antigravity (Test)"
    ),
    4: (
        "{VAR:FF00:1}CẢNH BÁO NỘI DUNG{VAR:FF00:0}{NEWLINE}"
        "Dành cho người chơi trưởng thành.{NEWLINE}"
        "{NEWLINE}"
        "Có ngôn từ mạnh, yếu tố nhạy cảm,{NEWLINE}"
        "bạo lực, sinh tử và hài đen.{NEWLINE}"
        "{NEWLINE}"
        "{VAR:FF00:1}Không phù hợp với trẻ em.{NEWLINE}"
        "Phiên bản: 4.0.3-RC8 (VI){VAR:FF00:0}"
    ),
    5: "Qua trang sau {VAR:0101:0} giây",
    6: "Nhấn nút A để sang trang tiếp",
    7: "Nhấn nút A để bắt đầu trò chơi",
    8: "Chụp màn hình, quét QQ vào nhóm",
}


# ---------------------------------------------------------------------------
# 2. Bank 0216: Prof. Oak's Intro Speech, Controls, Gender & Name (63 strings)
# ---------------------------------------------------------------------------
BANK_0216 = {
    0: (
        "..............................{NEWLINE}"
        "..............................{SCROLL}"
        "Khò... Khò... Khòòò...{NEWLINE}"
        "..............................{SCROLL}"
        "Hả?! Đã muộn thế này rồi ư?!{NEWLINE}"
        "Thôi chết! Hình như ta ngủ quên mất!{SCROLL}"
    ),
    1: (
        "...... ...... ......{NEWLINE}"
        "...... ...... ......{SCROLL}"
        "Khò... Khò... Khòòò...{NEWLINE}"
        "...... ...... ......{SCROLL}"
        "Ủa? Ngoài trời đã sáng rõ{NEWLINE}"
        "từ lúc nào rồi!{SCROLL}"
    ),
    2: (
        "...... ...... ......{NEWLINE}"
        "...... ...... ......{SCROLL}"
        "Khò... Khò... Khòòò...{NEWLINE}"
        "...... ...... ......{SCROLL}"
        "Hả?! Đã muộn thế này rồi ư?!{NEWLINE}"
        "Thôi chết! Hình như ta ngủ quên mất!{SCROLL}"
    ),
    3: (
        "...... ...... ......{NEWLINE}"
        "...... ...... ......{SCROLL}"
        "Chà... Trời sắp tối rồi.{NEWLINE}"
        "Sắp được nghỉ tay rồi đây...{SCROLL}"
        "...Khoan đã! Đang làm việc mà cứ{NEWLINE}"
        "nghĩ chuyện về nhà là không được!{SCROLL}"
    ),
    4: (
        "...... ...... ......{NEWLINE}"
        "...... ...... ......{SCROLL}"
        "Ừm, ừm, hừm...{NEWLINE}"
        "...... ...... ......{SCROLL}"
        "Hả? Ồ! Xin lỗi, xin lỗi nhé!{NEWLINE}"
        "Nãy ta mải đọc sách quá.{SCROLL}"
    ),
    5: (
        "...... ...... ......{NEWLINE}"
        "...... ...... ......{SCROLL}"
        "Khò... Khò... Khòòò...{NEWLINE}"
        "...... ...... ......{SCROLL}"
        "Ủa? Giờ này rồi mà vẫn{NEWLINE}"
        "còn khách ghé thăm sao?{SCROLL}"
    ),
    6: (
        "Xin lỗi vì đã để cháu đợi lâu!{SCROLL}"
        "Chào mừng đến với thế giới Pokémon!{SCROLL}"
        "Tên ta là Oak.{SCROLL}"
        "Mọi người thường gọi ta là{NEWLINE}"
        "Giáo sư Pokémon.{SCROLL}"
        "Nào, đây có phải là chuyến phiêu lưu{NEWLINE}"
        "đầu tiên của cháu không?{SCROLL}"
        "Trước tiên, hãy để ta giới thiệu đôi chút{NEWLINE}"
        "về thế giới này nhé!{SCROLL}"
    ),
    7: (
        "Pokémon Origin HeartGold{NEWLINE}"
        "Bản Hoàn Chỉnh 4.0: Đặc Biệt{NEWLINE}"
        "Chào mừng đến thế giới kỳ diệu này!{NEWLINE}"
        "Cùng sống lại niềm vui thuở ban đầu!"
    ),
    8: (
        "Hướng dẫn cách điều khiển{NEWLINE}"
        "Pokémon Origin HeartGold."
    ),
    9: (
        "Ta sẽ giải thích cách điều khiển.{NEWLINE}"
        "{NEWLINE}"
        "Cháu có thể điều khiển trò chơi{NEWLINE}"
        "bằng cách chạm vào màn hình dưới,{NEWLINE}"
        "gọi là Màn hình Cảm ứng.{NEWLINE}"
        "{NEWLINE}"
        "Hãy thử chạm vào nút ở góc{NEWLINE}"
        "dưới bên phải Màn hình Cảm ứng."
    ),
    10: (
        "Bằng cách chạm vào màn hình như vậy,{NEWLINE}"
        "cháu có thể xác nhận lựa chọn và{NEWLINE}"
        "chuyển sang câu thoại tiếp theo."
    ),
    11: (
        "Ngoài ra, nhấn nút A cũng có{NEWLINE}"
        "tác dụng tương tự như khi chạm{NEWLINE}"
        "vào biểu tượng chữ “A”."
    ),
    12: (
        "Trên Màn hình Cảm ứng,{NEWLINE}"
        "tùy từng tình huống sẽ có nhiều{NEWLINE}"
        "nút bấm khác nhau xuất hiện."
    ),
    13: (
        "Tiếp theo, ta sẽ giới thiệu{NEWLINE}"
        "cách dùng các phím bấm.{NEWLINE}"
        "{NEWLINE}"
        "Cháu có thể di chuyển nhân vật{NEWLINE}"
        "chính bằng cụm phím điều hướng."
    ),
    14: (
        "Tiếp theo là về các phím bấm.{NEWLINE}"
        "{NEWLINE}"
        "Dùng cụm phím điều hướng để{NEWLINE}"
        "di chuyển nhân vật chính.{NEWLINE}"
        "{NEWLINE}"
        "Cháu cũng dùng phím điều hướng{NEWLINE}"
        "khi cần chọn các mục."
    ),
    15: (
        "Ngoài việc chạm vào Màn hình{NEWLINE}"
        "Cảm ứng, cháu cũng có thể thao tác{NEWLINE}"
        "hoàn toàn bằng các phím bấm."
    ),
    16: (
        "Dùng để xác nhận, kiểm tra đồ vật{NEWLINE}"
        "và trò chuyện với mọi người.{NEWLINE}"
        "{NEWLINE}"
        "Dùng phím này để quay lại hoặc hủy."
    ),
    17: (
        "Nhấn phím này khi muốn{NEWLINE}"
        "mở bảng menu.{NEWLINE}"
        "{NEWLINE}"
        "Nhấn phím này để dùng nhanh vật{NEWLINE}"
        "phẩm đã đăng ký như Cần Câu{NEWLINE}"
        "hoặc Xe Đạp."
    ),
    18: "Cháu đã nắm rõ những điều vừa rồi chưa?",
    19: (
        "Bây giờ ta sẽ lần lượt giải thích{NEWLINE}"
        "các phím bấm thường dùng nhất{NEWLINE}"
        "trong trò chơi nhé."
    ),
    20: (
        "Dùng phím điều hướng để di chuyển{NEWLINE}"
        "nhân vật chính, cũng như để{NEWLINE}"
        "lựa chọn các mục.{NEWLINE}"
        "{NEWLINE}"
        "Dùng để xác nhận, kiểm tra đồ vật{NEWLINE}"
        "và trò chuyện với mọi người.{NEWLINE}"
        "{NEWLINE}"
        "Dùng phím này để quay lại hoặc hủy."
    ),
    21: (
        "Mở bảng menu.{NEWLINE}"
        "{NEWLINE}"
        "Nhấn phím này để dùng nhanh vật{NEWLINE}"
        "phẩm đã đăng ký như Cần Câu{NEWLINE}"
        "hoặc Xe Đạp."
    ),
    22: (
        "Màn hình phía dưới được gọi là{NEWLINE}"
        "“Màn hình Cảm ứng”.{NEWLINE}"
        "{NEWLINE}"
        "Tùy theo từng tình huống,{NEWLINE}"
        "Màn hình Cảm ứng sẽ hiển thị{NEWLINE}"
        "nhiều nút bấm khác nhau."
    ),
    23: (
        "Biểu tượng này xuất hiện khi có{NEWLINE}"
        "nhiều nút ở màn hình dưới.{NEWLINE}"
        "Hãy chạm vào nút trên màn hình{NEWLINE}"
        "dưới để đưa ra lựa chọn."
    ),
    24: (
        "Tiếp theo, ta sẽ giải thích{NEWLINE}"
        "cách sử dụng các phím bấm."
    ),
    25: "{VAR:0200:0}",
    26: (
        "Cháu đã hiểu rõ mọi thứ{NEWLINE}"
        "cho đến đây chưa?{VAR:0200:0}"
    ),
    27: (
        "Hãy chạm vào một nút trên{NEWLINE}"
        "Màn hình Cảm ứng bên dưới.{VAR:0200:0}"
    ),
    28: (
        "Từ giây phút này, cháu sẽ bước vào{NEWLINE}"
        "một thế giới mới và bắt đầu chuyến{NEWLINE}"
        "phiêu lưu với tư cách nhân vật chính!"
    ),
    29: (
        "Trong nhà, trên đường, ngoài bãi cỏ,{NEWLINE}"
        "trong hang động hay giữa rừng sâu...{NEWLINE}"
        "Hãy thử bắt chuyện với tất cả{NEWLINE}"
        "mọi người ở khắp nơi nhé."
    ),
    30: (
        "Giúp đỡ những người gặp khó khăn{NEWLINE}"
        "và giải đáp các câu đố,{NEWLINE}"
        "những con đường mới sẽ mở ra."
    ),
    31: (
        "Đôi khi mọi người sẽ thách đấu{NEWLINE}"
        "với cháu.{NEWLINE}"
        "Và cả những sinh vật hoang dã{NEWLINE}"
        "cũng có thể chặn đường cháu nữa.{NEWLINE}"
        "{NEWLINE}"
        "Khi vượt qua các đối thủ,{NEWLINE}"
        "cháu sẽ ngày càng mạnh mẽ hơn."
    ),
    32: (
        "Tuy nhiên, trở nên mạnh mẽ không phải{NEWLINE}"
        "là mục đích duy nhất của hành trình."
    ),
    33: (
        "Trên suốt chặng đường phiêu lưu,{NEWLINE}"
        "cháu sẽ gặp gỡ biết bao con người{NEWLINE}"
        "và trưởng thành qua từng cuộc gặp.{NEWLINE}"
        "{NEWLINE}"
        "Đó mới chính là mục tiêu quan trọng{NEWLINE}"
        "nhất của chuyến phiêu lưu này."
    ),
    34: (
        "Thế giới này là nơi sinh sống của{NEWLINE}"
        "những sinh vật gọi là Pokémon.{CLEAR}"
        "Chúng thực sự là những sinh vật{CLEAR}"
        "vô cùng kỳ diệu!{SCROLL}"
    ),
    35: (
        "Con người chúng ta chung sống hòa thuận{NEWLINE}"
        "với Pokémon như những người bạn.{SCROLL}"
        "Cùng nhau vui chơi, cùng nhau{NEWLINE}"
        "hợp sức làm việc.{SCROLL}"
        "Khi sát cánh chiến đấu cùng Pokémon,{NEWLINE}"
        "ta gắn kết với chúng bằng sợi dây sâu sắc...{SCROLL}"
        "Và để hiểu rõ hơn về Pokémon...{SCROLL}"
        "Mỗi ngày ta đều miệt mài nghiên cứu!{SCROLL}"
    ),
    36: (
        "Nào, bây giờ cháu hãy kể cho ta{NEWLINE}"
        "nghe đôi chút về bản thân nhé!{SCROLL}"
    ),
    37: (
        "Cháu là con trai?{NEWLINE}"
        "Hay là con gái?{CLEAR}"
        "Hãy chọn một bên nhé.{VAR:0200:0}"
    ),
    38: "Vậy cháu là con trai đúng không?{VAR:0200:0}",
    39: "Vậy cháu là con gái đúng không?{VAR:0200:0}",
    40: (
        "Bây giờ, hãy chọn ngoại hình và{NEWLINE}"
        "cho ta biết tên của cháu nhé!"
    ),
    41: "Tên cháu là {VAR:0103:0} phải không?{VAR:0200:0}",
    42: "Tên cháu là {VAR:0103:0} phải không?{VAR:0200:0}",
    43: (
        "{VAR:0103:0}!!{NEWLINE}"
        "Cháu đã sẵn sàng chưa?{SCROLL}"
        "Bây giờ, câu chuyện của riêng cháu{NEWLINE}"
        "cuối cùng cũng sắp sửa bắt đầu!{SCROLL}"
        "Dù vui hay buồn, biết bao điều{NEWLINE}"
        "tuyệt vời đang chờ đón cháu phía trước!{SCROLL}"
        "Mang theo lòng dũng cảm và ước mơ!{NEWLINE}"
        "Tiến vào thế giới Pokémon!{CLEAR}"
        "Lên đường thôi!{SCROLL}"
        "Vậy nhé, hẹn gặp lại cháu sau!{SCROLL}"
    ),
    44: "ĐIỀU KHIỂN",
    45: "PHIÊU LƯU",
    46: "KHÔNG CẦN",
    47: "CÓ",
    48: "KHÔNG",
    49: "TỰ ĐẶT TÊN",
    50: "Barry",
    51: "Harold",
    52: "Tyler",
    53: "Shane",
    54: "Clint",
    55: "Ralph",
    56: "Lewis",
    57: "Tommy",
    58: "CHỌN TÊN",
    59: "HỦY",
    60: "Chạm",
    61: "{VAR:0205}Có",
    62: "{VAR:0205}Không",
}


# ---------------------------------------------------------------------------
# 3. Bank 0246: Intro Tutorial / Unused Rowan Intro (33 strings)
# ---------------------------------------------------------------------------
BANK_0246 = {
    0: (
        "Ồ, xin chào!{NEWLINE}"
        "Cuối cùng cháu cũng tới rồi!{SCROLL}"
        "Chào mừng đến với thế giới Pokémon!{SCROLL}"
        "Tên ta là Rowan.{NEWLINE}"
        "Mọi người gọi ta là Giáo sư Pokémon.{SCROLL}"
        "Nhân tiện, đây có phải là chuyến{NEWLINE}"
        "phiêu lưu đầu tiên của cháu không?{SCROLL}"
        "Nếu cháu muốn, hãy để ta giới thiệu{NEWLINE}"
        "đôi chút nhé!{SCROLL}"
    ),
    1: (
        "Cháu sẽ dùng nhiều phím bấm khác{NEWLINE}"
        "nhau trong game. Để ta giải thích nhé."
    ),
    2: (
        "Dùng phím điều hướng để di chuyển{NEWLINE}"
        "nhân vật chính, cũng như để{NEWLINE}"
        "lựa chọn các mục.{NEWLINE}"
        "{NEWLINE}"
        "Dùng để xác nhận, kiểm tra đồ vật{NEWLINE}"
        "và trò chuyện với mọi người.{NEWLINE}"
        "{NEWLINE}"
        "Dùng phím này để quay lại hoặc hủy."
    ),
    3: (
        "Nhấn phím này khi muốn{NEWLINE}"
        "mở bảng menu.{NEWLINE}"
        "{NEWLINE}"
        "Dùng để đổi vị trí vật phẩm hoặc{NEWLINE}"
        "đăng ký Vật Phẩm Quan Trọng.{NEWLINE}"
        "{NEWLINE}"
        "Nếu có thắc mắc về cách chơi{NEWLINE}"
        "hoặc gặp khó khăn,{NEWLINE}"
        "hãy nhấn nút L hoặc R."
    ),
    4: (
        "Màn hình phía dưới được gọi là{NEWLINE}"
        "“Màn hình Cảm ứng”.{NEWLINE}"
        "{NEWLINE}"
        "Tùy theo từng tình huống,{NEWLINE}"
        "Màn hình Cảm ứng sẽ hiển thị{NEWLINE}"
        "nhiều nút bấm khác nhau.{NEWLINE}"
        "{NEWLINE}"
        "Cháu hãy tự mình chạm thử xem."
    ),
    5: (
        "Cháu sắp bước vào một thế giới{NEWLINE}"
        "nơi cháu sẽ tự mình dấn thân vào{NEWLINE}"
        "cuộc phiêu lưu của riêng mình."
    ),
    6: (
        "Hãy trò chuyện với mọi người ở thị trấn,{NEWLINE}"
        "trên đường, trong hang hay nhà cửa.{NEWLINE}"
        "Kiểm tra mọi thứ xung quanh để{NEWLINE}"
        "thu thập gợi ý và thông tin nhé."
    ),
    7: (
        "Giúp đỡ người gặp khó khăn và giải{NEWLINE}"
        "các câu đố để mở ra con đường mới.{NEWLINE}"
        "Hãy từng bước tiến về phía mục tiêu{NEWLINE}"
        "của mình nhé!"
    ),
    8: (
        "Đôi khi cháu sẽ được mời đấu Pokémon,{NEWLINE}"
        "hoặc phải chạm trán với những{NEWLINE}"
        "sinh vật hoang dã."
    ),
    9: (
        "Qua chuyến phiêu lưu, cháu sẽ trưởng{NEWLINE}"
        "thành hơn nhờ gặp gỡ và giao lưu{NEWLINE}"
        "với đủ mọi người."
    ),
    10: (
        "Đó chính là mục tiêu quan trọng{NEWLINE}"
        "nhất của chuyến phiêu lưu này.{NEWLINE}"
        "{NEWLINE}"
        "Nhấn nút A để quay lại."
    ),
    11: (
        "Thế giới này là nơi sinh sống{NEWLINE}"
        "của những sinh vật{SCROLL}"
        "được gọi là Pocket Monsters,{NEWLINE}"
        "hay gọi tắt là Pokémon:{CLEAR}"
        "những sinh vật đầy bí ẩn!{SCROLL}"
        "Con người chúng ta sống hòa thuận{NEWLINE}"
        "cùng Pokémon như những người bạn.{SCROLL}"
        "Cùng nhau vui chơi,{NEWLINE}"
        "cùng nhau làm việc.{SCROLL}"
        "Khi sát cánh chiến đấu cùng Pokémon,{NEWLINE}"
        "ta gắn kết với chúng thật sâu sắc...{SCROLL}"
        "Còn về phần ta,{NEWLINE}"
        "ta muốn tìm hiểu càng nhiều càng tốt{CLEAR}"
        "về các Pokémon,{CLEAR}"
        "nên ta dành trọn tâm huyết nghiên cứu.{SCROLL}"
        "Nào, trước tiên,{NEWLINE}"
        "hãy kể cho ta đôi chút về cháu nhé!{SCROLL}"
        "Cháu là con trai?{NEWLINE}"
        "Hay là con gái?"
    ),
    12: "Còn tên của cháu là...?",
    13: (
        "Ừm...{NEWLINE}"
        "Vậy tên cháu là {VAR:0103:0} à?{SCROLL}"
        "Quả là một cái tên rất hay!{SCROLL}"
    ),
    14: "Vậy quyết định thế nhé?",
    15: (
        "Cậu thiếu niên này là{NEWLINE}"
        "bạn của cháu.{SCROLL}"
        "Cháu có thể cho ta biết{NEWLINE}"
        "tên cậu ấy không?{SCROLL}"
    ),
    16: (
        "Cháu có thể cho ta biết{NEWLINE}"
        "tên cậu ấy không?{SCROLL}"
    ),
    17: (
        "Là {VAR:0103:1} phải không?{NEWLINE}"
        "Đúng tên này chứ?"
    ),
    18: (
        "{VAR:0103:0}!{SCROLL}"
        "Câu chuyện của riêng cháu{NEWLINE}"
        "sắp sửa bắt đầu rồi!{SCROLL}"
        "Từ nay về sau, cháu sẽ gặp gỡ{CLEAR}"
        "vô số Pokémon và biết bao con người,{CLEAR}"
        "ắt hẳn sẽ có thật nhiều điều thú vị!{SCROLL}"
        "Thế giới Pokémon chào đón cháu!{NEWLINE}"
        "Nào, chúng ta cùng lên đường thôi!"
    ),
    19: "ĐIỀU KHIỂN",
    20: "PHIÊU LƯU",
    21: "KHÔNG CẦN",
    22: "NAM",
    23: "NỮ",
    24: "OK",
    25: "TIẾP",
    26: "CÓ",
    27: "KHÔNG",
    28: "{VAR:0103:0}, đúng không?",
    29: "{VAR:0103:0}, đúng không?",
    30: (
        "Cháu là con trai?{NEWLINE}"
        "Hay là con gái?"
    ),
    31: (
        "{VAR:0103:0}!{SCROLL}"
        "Câu chuyện của riêng cháu{NEWLINE}"
        "sắp sửa bắt đầu rồi!{SCROLL}"
        "Từ nay về sau, cháu sẽ gặp gỡ{CLEAR}"
        "vô số Pokémon và biết bao con người,{CLEAR}"
        "ắt hẳn sẽ có thật nhiều điều thú vị!{SCROLL}"
        "Thế giới Pokémon chào đón cháu!{NEWLINE}"
        "Nào, chúng ta cùng lên đường thôi!"
    ),
    32: (
        "Cháu còn điều gì muốn hỏi nữa không?{SCROLL}"
        "Nếu muốn, ta có thể chỉ thêm cho cháu{NEWLINE}"
        "đủ mọi thứ đấy!{SCROLL}"
    ),
}


# ---------------------------------------------------------------------------
# 4. Bank 0439: Pallet Town Exterior (44 strings)
# ---------------------------------------------------------------------------
BANK_0439 = {
    0: (
        "Eevee của tôi cừ lắm phải không?{CLEAR}"
        "Giờ hai đứa tôi đang cùng làm bảo vệ{NEWLINE}"
        "cho cả thị trấn đấy!"
    ),
    1: (
        "Sức mạnh khoa học thật đáng kinh ngạc!{SCROLL}"
        "Ở vùng Johto có cả cơ sở giúp cháu{NEWLINE}"
        "trao đổi Pokémon với những người{CLEAR}"
        "ở tận bên kia đại dương đấy!"
    ),
    2: (
        "Thị trấn Pallet{NEWLINE}"
        "Sắc Trắng Khởi Đầu"
    ),
    3: "Nhà của {VAR:0103:0}",
    4: (
        "Viện Nghiên cứu Pokémon{NEWLINE}"
        "Giáo sư Oak"
    ),
    5: "Nhà của Blue",
    6: "Ồ! {VAR:0103:0}!",
    7: "Ồ! {VAR:0103:0}!",
    8: "Cháu định đi đâu một mình thế?{SCROLL}",
    9: (
        "Này! Đừng có đi ra ngoài mà không{NEWLINE}"
        "mang theo Pokémon chứ, nguy hiểm lắm!{SCROLL}"
        "Dọc đường tới thị trấn kế tiếp,{NEWLINE}"
        "Pokémon hoang dã cứ nhảy bổ ra{CLEAR}"
        "từ bụi cỏ cao suốt đấy!"
    ),
    10: (
        "Pokémon đáng yêu thật đấy!{NEWLINE}"
        "Cháu nhớ phải yêu thương nó thật tốt nhé!{SCROLL}"
    ),
    11: (
        "Hình như cháu vẫn chưa có Pokémon{NEWLINE}"
        "của riêng mình. Hãy đến chỗ Giáo sư Oak đi!{SCROLL}"
    ),
    12: "Eevee: Eeee-vee!",
    13: "Ồ, cháu nhận được một Pokémon dễ thương quá!",
    14: (
        "Nhưng trước khi lên đường phiêu lưu...{SCROLL}"
        "chẳng phải cháu nên chào tạm biệt{NEWLINE}"
        "mọi người trong thị trấn trước sao?{SCROLL}"
    ),
    15: (
        "Blue: Ồ! {VAR:0103:0}!{SCROLL}"
        "Blue: Đồ sâu ngủ này vừa mới bò{NEWLINE}"
        "ra khỏi giường đấy à?{SCROLL}"
        "Ông nội đã giao Squirtle cho tớ rồi nhé!"
    ),
    16: (
        "Blue: Ồ! {VAR:0103:0}!{SCROLL}"
        "Blue: Sao cậu tới trễ thế hả, đồ rùa bò?{NEWLINE}"
        "Tớ đã nhận Squirtle từ ông nội rồi nhé!"
    ),
    17: "Squirtle: Squir...tle!",
    18: (
        "Blue: Đừng đứng ngây ra đó nữa,{NEWLINE}"
        "mau vào nhận Pokémon của cậu đi!"
    ),
    19: (
        "Tôi còn nhớ hơn mười năm trước, một{NEWLINE}"
        "đứa trẻ trong thị trấn đã bị Tangela{CLEAR}"
        "kéo vào bụi cỏ rồi ăn thịt. Thế nên{CLEAR}"
        "từ đó trở đi, người ta mới dựng hàng{CLEAR}"
        "rào ở phía nam Thị trấn Pallet để{CLEAR}"
        "bảo vệ an toàn cho người dân."
    ),
    20: (
        "{VAR:0103:0}, dám chọn con đường gian nan{NEWLINE}"
        "của một Nhà huấn luyện Pokémon thực sự{CLEAR}"
        "cần rất nhiều dũng khí.{SCROLL}"
        "Là hàng xóm ở Thị trấn Pallet, trước khi{NEWLINE}"
        "cháu lên đường, cô có món quà muốn tặng cháu."
    ),
    21: (
        "Đây là đứa con của Poliwhirl nhà cô,{NEWLINE}"
        "bé Poliwag.{SCROLL}"
        "Nếu thích, cháu cứ đưa nó đi cùng.{NEWLINE}"
        "Cô tin nó sẽ giúp ích nhiều trên đường đấy!"
    ),
    22: "Đưa Poliwag cùng lên đường phiêu lưu?",
    23: (
        "Ủa? Cháu không cần sao?{SCROLL}"
        "Cô nghĩ bé Poliwag sẽ giúp ích được{NEWLINE}"
        "cho cháu đấy, {VAR:0103:0}.{SCROLL}"
        "Khi nào cần thì cứ quay lại tìm cô nhé!"
    ),
    24: (
        "Cháu đang mang theo nhiều Pokémon quá,{NEWLINE}"
        "không còn chỗ cho bé Poliwag rồi.{SCROLL}"
        "Hãy sắp xếp lại đội hình rồi quay lại nhé."
    ),
    25: (
        "{VAR:0103:0} đã nhận được Poliwag{NEWLINE}"
        "từ người hàng xóm!"
    ),
    26: (
        "Đặt biệt danh cho Poliwag vừa{NEWLINE}"
        "nhận được?{VAR:0200:0}"
    ),
    27: (
        "Đặt biệt danh là {VAR:0101:1}{NEWLINE}"
        "được chứ?{VAR:0200:0}"
    ),
    28: "Nhớ chăm sóc bé Poliwag thật tốt nhé!",
    29: (
        "Mấy hôm trước lúc sửa lại đường điện{NEWLINE}"
        "trong nhà, cô tìm thấy thứ này.{CLEAR}"
        "Chắc chắn nó sẽ có ích cho chuyến đi.{CLEAR}"
        "Nào, cháu cầm lấy đi!"
    ),
    30: (
        "{VAR:0103:0} đã nhận được Light Ball{NEWLINE}"
        "từ người hàng xóm!"
    ),
    31: (
        "Mấy hôm trước lúc dọn bếp ga trong nhà,{NEWLINE}"
        "cô tìm thấy thứ này.{CLEAR}"
        "Chắc chắn nó sẽ có ích cho chuyến đi.{CLEAR}"
        "Nào, cháu cầm lấy đi!"
    ),
    32: (
        "{VAR:0103:0} đã nhận được Charcoal{NEWLINE}"
        "từ người hàng xóm!"
    ),
    33: (
        "Anh {VAR:0103:0} ơi,{NEWLINE}"
        "anh có thấy Wade đâu không?{SCROLL}"
        "Dạo này em chẳng mấy khi thấy anh ấy{NEWLINE}"
        "chơi trong thị trấn cả."
    ),
    34: (
        "Chị {VAR:0103:0} ơi,{NEWLINE}"
        "chị có thấy Wade đâu không?{SCROLL}"
        "Dạo này em chẳng mấy khi thấy anh ấy{NEWLINE}"
        "chơi trong thị trấn cả."
    ),
    35: (
        "Hóa ra Wade lén chạy ra ngoài thị trấn{NEWLINE}"
        "để chơi với Pokémon!{CLEAR}"
        "Vậy mà chẳng bao giờ rủ em theo. Hứ!"
    ),
    36: "Spearow: Speeee-ro!",
    37: (
        "Hihi! Lần trước em lén đi theo Wade{NEWLINE}"
        "ra Tuyến đường 1 và bắt được chú{CLEAR}"
        "Spearow nhỏ này đấy! Thế là cuối cùng{CLEAR}"
        "em cũng có Pokémon của riêng mình rồi!"
    ),
    38: "Corsola: Cor-sola!",
    39: "Tentacool: Ten-ta!",
    40: "Tentacruel: Ten-ta!",
    41: "Goldeen: Gol-deen!",
    42: (
        "Vùng biển phía nam Thị trấn Pallet nằm{NEWLINE}"
        "ngay trên đứt gãy núi lửa.{CLEAR}"
        "Mỗi khi có chấn động địa chất ngoài đó,{CLEAR}"
        "các Pokémon hoảng sợ lại kéo nhau bơi{CLEAR}"
        "về phía Thị trấn Pallet."
    ),
    43: (
        "Ồ, {VAR:0103:0} đấy à. Nghe nói cháu sắp{NEWLINE}"
        "lên đường phiêu lưu.{CLEAR}"
        "Đi xa một mình vất vả lắm đấy.{CLEAR}"
        "Cầm lấy thứ này đi, mong là giúp được cháu."
    ),
}


# ---------------------------------------------------------------------------
# 5. Bank 0538: Player's Bedroom 2F in Pallet Town (#0..#24)
# ---------------------------------------------------------------------------
BANK_0538 = {
    0: (
        "{VAR:0103:0} bật máy tính PC và{NEWLINE}"
        "kiểm tra Hộp thư!{SCROLL}"
    ),
    1: "Chẳng có lấy 1 bức thư nào...",
    2: (
        "Có một chiếc máy chơi game Switch!{SCROLL}"
        "Những tựa game ăn khách nhất hiện nay là...{SCROLL}"
        "The Legend of Zelda, dòng game{NEWLINE}"
        "Mario...!{SCROLL}"
        "Còn Pokémon Sword & Shield với bản{NEWLINE}"
        "làm lại Diamond & Pearl thì có vẻ{CLEAR}"
        "không được ưa chuộng cho lắm!"
    ),
    3: (
        "Không đâu êm bằng giường của mình!{NEWLINE}"
        "Nghỉ ngơi một lát thôi.{SCROLL}"
    ),
    4: "A, cả người khỏe khoắn hẳn lên!",
    5: (
        "Mạng ở nhà chập chờn quá.{NEWLINE}"
        "Tạm thời chưa đăng nhập hộp thư được!"
    ),
    6: "Bản nhạc 1!",
    7: "Bản nhạc 2!",
    8: "Bản nhạc 3!",
    9: "Bản nhạc 4!",
    10: "Bản nhạc 5!",
    11: "Bản nhạc 6!",
    12: "Bản nhạc 7!",
    13: "Bản nhạc 8!",
    14: "Bản nhạc 9!",
    15: "Bản nhạc 10!",
    16: (
        "Dùng máy Switch nghe chút nhạc{NEWLINE}"
        "thư giãn đầu óc nhé?"
    ),
    17: "Nhạc êm dịu,{NEWLINE}bình yên",
    18: "Nhạc chiến đấu{NEWLINE}sôi động",
    19: "Nhạc kỳ ảo,{NEWLINE}bí ẩn",
    20: "Nhạc uy nghiêm,{NEWLINE}hùng tráng",
    21: "Thôi, tắt máy{NEWLINE}đi vậy.",
    22: (
        "Tình cờ trên người đang có sẵn giấy viết thư.{SCROLL}"
        "Dùng giấy thư viết đôi lời ngọt ngào{NEWLINE}"
        "gửi cho nửa kia nhé?"
    ),
    23: (
        "{VAR:0103:0}: Ừm... Nên viết thế nào đây...{NEWLINE}"
        "À, viết thế này đi!"
    ),
    24: "{VAR:0103:0}: Hihi, viết cũng ổn phết.",
}


# ---------------------------------------------------------------------------
# 6. Bank 0537: Player's House 1F in Pallet Town (#0..#31)
# ---------------------------------------------------------------------------
BANK_0537 = {
    0: (
        "Mẹ: Ôi kìa, {VAR:0103:0}! Cuối cùng con{NEWLINE}"
        "cũng dậy rồi.{SCROLL}"
        "Con phải khẩn trương lên chứ! Đừng để{NEWLINE}"
        "Giáo sư Oak phải đợi lâu.{SCROLL}"
        "Mẹ: Dù sao thì hôm nay cũng là một ngày{NEWLINE}"
        "vô cùng trọng đại với con.{SCROLL}"
        "Là ngày con chính thức lên đường làm{NEWLINE}"
        "Nhà huấn luyện Pokémon mà!{SCROLL}"
    ),
    1: (
        "Mẹ: Ôi kìa, {VAR:0103:0}! Cuối cùng con{NEWLINE}"
        "cũng dậy rồi.{SCROLL}"
        "Con phải khẩn trương lên chứ! Đừng để{NEWLINE}"
        "Giáo sư Oak phải đợi lâu.{SCROLL}"
        "Mẹ: Dù sao thì hôm nay cũng là một ngày{NEWLINE}"
        "vô cùng trọng đại với con.{SCROLL}"
        "Là ngày con chính thức lên đường làm{NEWLINE}"
        "Nhà huấn luyện Pokémon mà!{SCROLL}"
    ),
    2: (
        "{VAR:0103:0}: Tối qua con háo hức quá{NEWLINE}"
        "không tài nào chợp mắt được...{SCROLL}"
        "...nên sáng nay mới ngủ quên mất...{SCROLL}"
    ),
    3: (
        "Mẹ: {VAR:0103:0} này, chắc con đã mơ về{NEWLINE}"
        "biết bao chuyến phiêu lưu cùng Pokémon nhỉ!{SCROLL}"
        "Mẹ: Con đã quyết tâm chọn con đường{NEWLINE}"
        "trở thành Nhà huấn luyện Pokémon.{SCROLL}"
        "Mẹ cũng mừng cho con lắm.{SCROLL}"
        "Mẹ: Thôi không nói dài dòng nữa. Mẹ đã{NEWLINE}"
        "chuẩn bị sẵn hết đồ đạc cho con rồi!...{SCROLL}"
    ),
    4: (
        "{VAR:0103:0}: Và rồi một ngày nào đó,{NEWLINE}"
        "con sẽ trở thành Nhà vô địch Liên đoàn Pokémon!{SCROLL}"
    ),
    5: (
        "{VAR:0103:0}: Mẹ cứ yên tâm nhé.{NEWLINE}"
        "Con nhất định sẽ tự chăm sóc tốt bản thân.{SCROLL}"
    ),
    6: (
        "Mẹ: Ừ, mẹ tin ở con. Cũng muộn rồi đấy.{SCROLL}"
        "Con mau qua chỗ Giáo sư Oak đi,{NEWLINE}"
        "đừng để trễ giờ nhé.{SCROLL}"
    ),
    7: (
        "Mẹ: Mang đôi giày này vào thì con sẽ{NEWLINE}"
        "chạy nhanh hơn bình thường đấy.{SCROLL}"
        "Mẹ chắc chắn nó sẽ giúp ích nhiều cho{NEWLINE}"
        "chuyến hành trình của con, {VAR:0103:0}!{SCROLL}"
    ),
    8: (
        "{VAR:0103:0} đã nhận được{NEWLINE}"
        "Pokégear!{SCROLL}"
    ),
    9: "!!!9{SCROLL}",
    10: "!!!10",
    11: "!!!11",
    12: (
        "Mẹ: Để mẹ đọc hướng dẫn sử dụng nhé.{SCROLL}"
        "Chọn biểu tượng Pokégear ở menu Màn hình{NEWLINE}"
        "Cảm ứng, rồi chọn biểu tượng điện thoại.{SCROLL}"
    ),
    13: (
        "Mẹ: Pokémon con nhận từ chỗ Giáo sư{NEWLINE}"
        "đáng yêu quá đi mất!{SCROLL}"
        "Giáo sư còn nhờ con hoàn thiện Pokédex{NEWLINE}"
        "giúp ông ấy nữa sao? Nghe vất vả đấy.{SCROLL}"
        "Nhưng được tin tưởng giao phó trọng trách{NEWLINE}"
        "như vậy thật đáng tự hào!{SCROLL}"
        "À phải rồi! Đôi giày chạy bộ mẹ đặt mua{NEWLINE}"
        "cho con vừa mới giao tới đấy!{SCROLL}"
    ),
    14: (
        "Mẹ: Sao thế con? Trên đường phiêu lưu{NEWLINE}"
        "có chuyện gì phiền lòng à?{SCROLL}"
        "Không sao đâu. Chỉ cần con kiên định và{NEWLINE}"
        "không bỏ cuộc, con sẽ thành Nhà huấn luyện giỏi.{SCROLL}"
        "Mẹ luôn ủng hộ con hết mình!"
    ),
    15: (
        "Mẹ: Trên đường phiêu lưu thế nào cũng gặp{NEWLINE}"
        "chuyện phiền lòng.{SCROLL}"
        "Nhưng không sao đâu.{SCROLL}"
        "Chỉ cần kiên định và không bỏ cuộc, con{NEWLINE}"
        "sẽ trở thành một Nhà huấn luyện xuất sắc.{SCROLL}"
        "Nên mẹ cũng muốn phụ con một tay!{NEWLINE}"
        "Nhưng mẹ giúp gì được nhỉ?{SCROLL}"
        "À, nghĩ ra rồi!{SCROLL}"
        "Mỗi khi nhận được tiền thưởng, con cứ gửi{NEWLINE}"
        "mẹ một ít để mẹ giữ tiết kiệm giúp cho!{SCROLL}"
        "Hành trình còn dài lắm, nên tiền bạc{NEWLINE}"
        "rất quan trọng đấy!{SCROLL}"
        "Con thấy sao?{NEWLINE}"
        "Có muốn mẹ giữ tiền tiết kiệm hộ không?{VAR:0200:0}"
    ),
    16: (
        "Mẹ: Trên đường phiêu lưu có gặp chuyện gì{NEWLINE}"
        "phiền lòng không con?{SCROLL}"
        "Không sao đâu. Chỉ cần kiên định không bỏ{NEWLINE}"
        "cuộc, con sẽ thành Nhà huấn luyện xuất sắc.{SCROLL}"
        "Nên mẹ cũng muốn phụ con một tay!{NEWLINE}"
        "Nhưng mẹ giúp gì được nhỉ?{SCROLL}"
        "À, nghĩ ra rồi!{SCROLL}"
        "Mỗi khi nhận được tiền thưởng, con cứ gửi{NEWLINE}"
        "mẹ một ít để mẹ giữ tiết kiệm giúp cho!{SCROLL}"
        "Hành trình còn dài lắm, nên tiền bạc{NEWLINE}"
        "rất quan trọng đấy!{SCROLL}"
        "Con thấy sao?{NEWLINE}"
        "Có muốn mẹ giữ tiền tiết kiệm hộ không?{VAR:0200:0}"
    ),
    17: (
        "Mẹ: Mẹ hiểu rồi, cứ giao cho mẹ!{SCROLL}"
        "... ... ...{SCROLL}"
        "...Ra ngoài nhớ phải tự chăm sóc bản thân{NEWLINE}"
        "thật tốt nhé!{SCROLL}"
        "Nếu thấy mệt thì cứ về nhà nằm nghỉ trên{NEWLINE}"
        "giường, chốc lát là khỏe lại ngay.{SCROLL}"
        "Pokémon là những người bạn vô cùng quan trọng.{SCROLL}"
        "Cùng nhau đồng lòng thì không gì là{NEWLINE}"
        "không thể làm được!{SCROLL}"
        "Được rồi, thượng lộ bình an nhé con!"
    ),
    18: (
        "Mẹ: Tự mình quản lý chi tiêu cũng là{NEWLINE}"
        "cách rèn luyện rất tốt.{SCROLL}"
        "Ra ngoài nhớ phải tự chăm sóc bản thân{NEWLINE}"
        "thật tốt nhé!{SCROLL}"
        "Nếu thấy mệt thì cứ về nhà nằm nghỉ trên{NEWLINE}"
        "giường, chốc lát là khỏe lại ngay.{SCROLL}"
        "Pokémon là những người bạn vô cùng quan trọng.{SCROLL}"
        "Cùng nhau đồng lòng thì không gì là{NEWLINE}"
        "không thể làm được!{SCROLL}"
        "Được rồi, đi đường cẩn thận nhé con!"
    ),
    19: (
        "Mẹ: Cố lên nhé, {VAR:0103:0}!{NEWLINE}"
        "Mẹ luôn cổ vũ cho con!"
    ),
    20: (
        "Mẹ: Mừng con về nhà! Trông con có vẻ{NEWLINE}"
        "đã nỗ lực rất nhiều nhỉ.{SCROLL}"
        "Phòng con trên lầu hai ngày nào mẹ cũng{NEWLINE}"
        "dọn dẹp sạch sẽ đấy.{SCROLL}"
        "Lên ngủ một giấc là tràn đầy năng lượng{NEWLINE}"
        "ngay thôi!{SCROLL}"
        "Hay là... con về để tính chuyện{NEWLINE}"
        "tiền tiết kiệm?{VAR:0200:0}"
    ),
    21: "Mẹ: Đừng tự ép mình quá sức nhé con.",
    22: (
        "Mẹ: Ủa? Con có gửi đồng tiền tiết kiệm{NEWLINE}"
        "nào ở chỗ mẹ đâu."
    ),
    23: (
        "Mẹ: Mẹ sẽ giữ gìn cẩn thận giúp con.{NEWLINE}"
        "Con cũng tiếp tục cố gắng nhé!"
    ),
    24: (
        "{VAR:0103:0} này,{NEWLINE}"
        "cách tiêu tiền thế nào{CLEAR}"
        "phải suy tính cho kỹ đấy nhé!"
    ),
    25: "Con có muốn gửi tiết kiệm không?{VAR:0200:0}",
    26: (
        "Mẹ: Ủa? Con hết sạch tiền tiêu vặt rồi à!{SCROLL}"
        "Tiêu xài hoang phí là không được đâu nhé.{NEWLINE}"
        "Nhưng khoản này con giống mẹ nên mẹ yên tâm!"
    ),
    27: (
        "Mẹ: Hộp tiết kiệm chỗ mẹ đầy ắp rồi,{NEWLINE}"
        "không thể giữ thêm được nữa."
    ),
    28: (
        "Mẹ: Con đang mang nhiều tiền quá rồi,{NEWLINE}"
        "mẹ không thể đưa thêm cho con được nữa."
    ),
    29: "RÚT TIỀN",
    30: "GỬI TIỀN",
    31: "ĐỔI Ý",
}


# ---------------------------------------------------------------------------
# 7. Bank 0442: Blue's House in Pallet Town (Daisy, Town Map, Grooming)
# ---------------------------------------------------------------------------
BANK_0442 = {
    0: (
        "Daisy: Chào em, {VAR:0103:0}!{CLEAR}"
        "Chuyến phiêu lưu bên ngoài có thú vị đến{NEWLINE}"
        "mấy thì cũng nhớ thường xuyên về thăm{CLEAR}"
        "Thị trấn Pallet nhé!"
    ),
    1: (
        "Daisy: Hoan nghênh em! Em tới đúng lúc{NEWLINE}"
        "lắm, vừa hay đến giờ thưởng trà. Ủa?{CLEAR}"
        "Pokémon của em trông hơi lấm bẩn kìa!{CLEAR}"
        "Nếu để chị chải lông cho thì nó sẽ{CLEAR}"
        "xinh xắn hơn, mà đôi khi còn đỡ bị{CLEAR}"
        "nóng bức nữa. Em thấy sao?{CLEAR}"
        "Để chị chải lông cho nhé?{VAR:0200:0}"
    ),
    2: "Daisy: Chị chải lông cho bé nào đây?{SCROLL}",
    3: "{VAR:0100:0} trông có vẻ rất thoải mái!",
    4: (
        "Daisy: Xong rồi! Trông xinh xắn hẳn lên!{NEWLINE}"
        "Ô hô hô, đúng là một Pokémon đáng yêu!"
    ),
    5: (
        "Daisy: Giờ này mỗi ngày chị đều pha trà,{NEWLINE}"
        "lần sau lại ghé chơi nhé!"
    ),
    6: (
        "Daisy: Em không cần chải lông sao?{NEWLINE}"
        "Vậy chị em mình cùng uống trà nhé."
    ),
    7: "Daisy: Ô hô hô! Trứng thì đâu có chải lông được.",
    8: (
        "Daisy: Ô hô hô, em chăm sóc cho Pokémon{NEWLINE}"
        "tận tình thật đấy! À phải rồi! Để chị{CLEAR}"
        "cho em số điện thoại của cậu em trai chị.{CLEAR}"
        "Nó đang làm Thủ lĩnh Nhà thi đấu ở{CLEAR}"
        "Viridian đấy. Em đã thách đấu nó chưa?{CLEAR}"
        "Sao nào? Em có muốn lưu số không?{VAR:0200:0}"
    ),
    9: (
        "{VAR:0103:0} đã lưu số của Blue{NEWLINE}"
        "vào Pokégear!"
    ),
    10: (
        "Daisy: Nếu đổi ý thì cứ gọi cho nó nhé.{SCROLL}"
        "Tuy hơi kiêu ngạo một chút, nhưng thực{NEWLINE}"
        "ra thằng bé hay ngại ngùng lắm...{SCROLL}"
        "Tối Chủ nhật chắc nó sẽ rảnh đấy...{NEWLINE}"
        "Hihi!"
    ),
    11: (
        "Daisy: Ủa? Em không lưu số sao?{NEWLINE}"
        "Vậy à...{CLEAR}"
        "Tiếc thật đấy."
    ),
    12: (
        "Daisy: Em có muốn lưu số điện thoại{NEWLINE}"
        "của em trai chị không?{VAR:0200:0}"
    ),
    13: (
        "Daisy: Ồ, {VAR:0103:0} đấy à!{SCROLL}"
        "Chị nghe nói em cũng sắp lên đường phiêu{NEWLINE}"
        "lưu cùng Pokémon giống cậu em Blue của chị.{SCROLL}"
        "Daisy: Vừa hay chị có món đồ này chắc chắn{NEWLINE}"
        "sẽ giúp ích cho chuyến đi của em.{SCROLL}"
        "Nào, em cầm lấy đi!"
    ),
    14: (
        "Daisy: Ủa? {VAR:0103:0} đấy à? Chẳng phải{NEWLINE}"
        "hôm nay em phải tới phòng thí nghiệm của{CLEAR}"
        "ông nội để nhận Pokémon đi phiêu lưu sao?{SCROLL}"
        "Daisy: Cậu em Blue của chị đã đi từ đời{NEWLINE}"
        "nào rồi. Em cũng mau tới đó đi!"
    ),
    15: (
        "Daisy: Đó là Bản Đồ Thị Trấn. Khi đi đường{NEWLINE}"
        "cứ thường xuyên lấy ra xem thì sẽ chẳng{CLEAR}"
        "bao giờ sợ bị lạc đâu!"
    ),
    16: (
        "Ở đây cũng có máy Switch!{SCROLL}"
        "Xem ra máy Switch cũng rất thịnh hành{NEWLINE}"
        "ở vùng Kanto nhỉ!"
    ),
    17: "...Chưa cắm dây nguồn.",
    18: "{VAR:0103:0} đã nhận được Town Map!",
    35: "Poliwag: Pooo-li!",
    36: (
        "Mr. Mime: Bar...ri...{SCROLL}"
        "Mr. Mime thường xuyên phụ giúp Mẹ{NEWLINE}"
        "dọn dẹp việc nhà."
    ),
}


# ---------------------------------------------------------------------------
# 8. Bank 0444: Prof. Oak's Lab in Pallet Town (Starter Choice & Rival Battle)
# ---------------------------------------------------------------------------
BANK_0444 = {
    0: (
        "GS. Oak: À, {VAR:0103:0}! Chuyến hành{NEWLINE}"
        "trình của cháu vẫn thuận lợi chứ?{SCROLL}"
        "Nếu cảm thấy thực lực đã đủ vững vàng,{NEWLINE}"
        "sao cháu không thử thách đấu các Nhà thi đấu?{SCROLL}"
    ),
    1: (
        "GS. Oak: À, {VAR:0103:0}! Chuyến hành{NEWLINE}"
        "trình của cháu vẫn thuận lợi chứ?{SCROLL}"
        "Nếu cảm thấy thực lực đã đủ vững vàng,{NEWLINE}"
        "sao cháu không thử thách đấu các Nhà thi đấu?{SCROLL}"
    ),
    2: (
        "Pokédex dùng thấy thế nào hả cháu?{SCROLL}"
        "Ừm hứm...{SCROLL}"
    ),
    3: (
        "Khi nào có dịp đi ngang qua đây,{NEWLINE}"
        "nhớ ghé thăm ta nhé."
    ),
    33: (
        "Trên giá sách của viện nghiên cứu có rất{NEWLINE}"
        "nhiều ghi chép kiến thức cơ bản.{SCROLL}"
        "Nếu còn điều gì bỡ ngỡ về việc đi phiêu lưu,{NEWLINE}"
        "cháu nên đọc thử các cuốn sách trên kệ nhé."
    ),
    34: (
        "{VAR:0103:0} và Blue chịu giúp hoàn thiện{NEWLINE}"
        "Pokédex thực sự có ý nghĩa rất lớn với Giáo sư.{SCROLL}"
        "Một ngày nào đó, dữ liệu trong đó sẽ trở{NEWLINE}"
        "thành kho tàng tri thức vô giá!"
    ),
    35: (
        "Ồ, {VAR:0103:0} tới rồi đấy à!{SCROLL}"
        "Giáo sư Oak thường xuyên tham gia các{NEWLINE}"
        "chương trình phát thanh ăn khách.{CLEAR}"
        "Ông ấy là người nổi tiếng của Thị trấn Pallet đấy!"
    ),
    36: (
        "Mẹo Phiêu Lưu:{NEWLINE}"
        "Chạm vào nút A trên Màn hình Cảm ứng,{SCROLL}"
        "bụp! Cháu có thể trò chuyện và kiểm tra đồ vật!{SCROLL}"
        "Nhấn nút X để bật chế độ điều khiển bằng{NEWLINE}"
        "Màn hình Cảm ứng.{SCROLL}"
        "Nhấn nút X lần nữa để quay lại như cũ."
    ),
    37: (
        "Trên máy tính PC có thư điện tử mới!{SCROLL}"
        "... ... ...{SCROLL}"
        "Xin chào Giáo sư Oak! Công việc nghiên cứu{NEWLINE}"
        "của thầy vẫn tiến triển thuận lợi chứ ạ?{SCROLL}"
        "Bên em thì... vẫn cứ từ từ thôi ạ!{SCROLL}"
        "Nhân tiện, em nghe nói {VAR:0103:0} đang{NEWLINE}"
        "nỗ lực hết mình ở vùng Johto!{SCROLL}"
        "Bên này chúng em cũng nghe danh và{NEWLINE}"
        "ai nấy đều vui mừng lắm!{SCROLL}"
        "-Elm, Thị trấn New Bark"
    ),
    38: (
        "Trên máy tính PC có thư điện tử mới!{SCROLL}"
        "... ... ...{SCROLL}"
        "Thưa Giáo sư Oak, em đã đọc báo cáo nghiên{NEWLINE}"
        "cứu của thầy rồi. Thực sự vô cùng xuất sắc!"
    ),
    39: (
        "GS. Oak: Cuối cùng cháu cũng tới! Ngày{NEWLINE}"
        "trọng đại thế này mà lại ngủ quên sao!{SCROLL}"
        "Đối với mọi thiếu niên ước mơ trở thành{NEWLINE}"
        "Nhà huấn luyện Pokémon...{SCROLL}"
        "nhận lấy Pokémon đầu tiên của riêng mình{NEWLINE}"
        "chính là khởi đầu của chuyến phiêu lưu!"
    ),
    40: (
        "GS. Oak: Cuối cùng cháu cũng tới! Ngày{NEWLINE}"
        "trọng đại thế này mà lại ngủ quên sao!{SCROLL}"
        "Đối với mọi thiếu nữ ước mơ trở thành{NEWLINE}"
        "Nhà huấn luyện Pokémon...{SCROLL}"
        "nhận lấy Pokémon đầu tiên của riêng mình{NEWLINE}"
        "chính là khởi đầu của chuyến phiêu lưu!"
    ),
    41: (
        "GS. Oak: Nào!{SCROLL}"
        "Ngay phía sau ta đây chính là những người{NEWLINE}"
        "bạn đồng hành đầu tiên mà ta đã chuẩn bị{CLEAR}"
        "cho các Nhà huấn luyện mới!"
    ),
    42: (
        "GS. Oak: Ba quả Poké Ball này chứa những{NEWLINE}"
        "Pokémon do chính tay ta tuyển chọn kỹ lưỡng!{SCROLL}"
        "Hãy chọn một Pokémon cháu yêu thích nhất{NEWLINE}"
        "làm bạn đồng hành đầu tiên trên hành trình nhé!"
    ),
    43: (
        "GS. Oak: Ồ! Pokémon hệ Lửa,{NEWLINE}"
        "cháu chọn Charmander chứ?{VAR:0200:0}"
    ),
    44: (
        "GS. Oak: À... Quả cầu này vốn dĩ là{NEWLINE}"
        "của Squirtle.{SCROLL}"
        "Nhưng vì cháu tới muộn quá, {VAR:0103:0} ạ,{NEWLINE}"
        "nên cháu trai Blue của ta đã chọn Squirtle{CLEAR}"
        "trước mất rồi. Vì thế ta đặt Pikachu vào thay.{SCROLL}"
        "Đó là một chú chuột Điện rất cá tính đấy!{NEWLINE}"
        "Cháu có muốn chọn Pikachu không?{VAR:0200:0}{SCROLL}"
    ),
    45: (
        "GS. Oak: Ra vậy!{NEWLINE}"
        "Pokémon hệ Cỏ, Bulbasaur chứ?{VAR:0200:0}"
    ),
    46: "Pokémon này trông tràn đầy sức sống đấy!{SCROLL}",
    47: (
        "Không cần phải vội.{NEWLINE}"
        "Cứ suy nghĩ thật kỹ rồi chọn."
    ),
    48: (
        "{VAR:0103:0} đã nhận được {VAR:0100:1}{NEWLINE}"
        "từ Giáo sư Oak!"
    ),
    49: (
        "Cháu có muốn đặt biệt danh cho{NEWLINE}"
        "{VAR:0100:1} vừa nhận được không?{VAR:0200:0}"
    ),
    50: (
        "Đặt biệt danh là {VAR:0101:1}{NEWLINE}"
        "được chứ?{VAR:0200:0}"
    ),
    51: (
        "Ủa?{NEWLINE}"
        "Cháu đang mang đầy Pokémon trên người rồi.{SCROLL}"
        "Hãy sắp xếp lại chỗ trống rồi quay lại nhé."
    ),
    52: (
        "GS. Oak: Khi gặp Pokémon hoang dã,{NEWLINE}"
        "cháu hãy cố gắng thu phục chúng nhé!{SCROLL}"
        "Không ngừng làm đầy Pokédex chắc chắn sẽ{NEWLINE}"
        "giúp ích rất nhiều cho hành trình của cháu!"
    ),
    53: (
        "GS. Oak: Ta không còn điều gì cần dặn dò{NEWLINE}"
        "thêm nữa.{CLEAR}"
        "Hãy tận hưởng trọn vẹn chuyến hành trình{CLEAR}"
        "cùng Pokémon của mình nhé!"
    ),
    54: (
        "Đây là Pokémon của Giáo sư Oak.{NEWLINE}"
        "Nào nào, tự tiện lấy trộm là xấu lắm đấy!"
    ),
    58: (
        "GS. Oak: Sao nào? Dắt theo Pokémon đi cùng{NEWLINE}"
        "bên cạnh như vậy tâm trạng cũng vui hơn nhỉ?{SCROLL}"
        "Cứ thế mà cùng nhau đi khám phá khắp{NEWLINE}"
        "vùng Kanto nhé!{SCROLL}"
        "Còn khi nào Pokémon của cháu bị thương...{SCROLL}"
    ),
    59: (
        "...thì cứ dùng cỗ máy ở đằng kia để{NEWLINE}"
        "hồi phục cho chúng.{SCROLL}"
        "Cách dùng đơn giản lắm! Chỉ cần kiểm tra{NEWLINE}"
        "chiếc máy tính trên bàn của ta là được!{SCROLL}"
    ),
    60: (
        "GS. Oak: Ồ, {VAR:0103:0} đấy à!{SCROLL}"
        "Cháu đợi ta một lát nhé."
    ),
    61: (
        "Đây là Pokémon của Giáo sư.{NEWLINE}"
        "Đừng tự tiện đụng vào thì hơn..."
    ),
    62: (
        "GS. Oak: À, {VAR:0103:0} đấy ư!{SCROLL}"
        "Ta đã chuẩn bị sẵn Pokémon cho cháu rồi.{NEWLINE}"
        "Hãy chọn một bé mà cháu thích nhé!"
    ),
    64: (
        "GS. Oak: Trước khi Poké Ball được phát minh,{NEWLINE}"
        "mọi người đều thả Pokémon ra ngoài để cùng{CLEAR}"
        "nhau đi du hành.{SCROLL}"
        "GS. Oak: Hãy mở danh sách đội hình mà xem.{NEWLINE}"
        "Pokémon đầu tiên sẽ đi theo ngay sau lưng cháu.{CLEAR}"
        "Tất nhiên, cất Pokémon trong Poké Ball thì{CLEAR}"
        "rất tiện lợi. Nhưng ta tin rằng việc cùng{CLEAR}"
        "nhau sánh bước cũng mang một ý nghĩa riêng.{SCROLL}"
        "Điều đó có ảnh hưởng nhất định đến sự{NEWLINE}"
        "trưởng thành hay tiến hóa của chúng...{SCROLL}"
        "GS. Oak: Nào, {VAR:0103:0}. Bây giờ cháu đã{NEWLINE}"
        "có Pokémon đầu tiên và sắp sửa lên đường{CLEAR}"
        "làm Nhà huấn luyện. Trước khi cuộc phiêu lưu{CLEAR}"
        "bắt đầu, ta còn một món đồ quan trọng nữa{CLEAR}"
        "muốn trao cho cháu..."
    ),
    65: (
        "GS. Oak: Đây là Pokédex do chính ta{NEWLINE}"
        "phát minh!{SCROLL}"
        "Nó tự động ghi lại các Pokémon cháu từng gặp{NEWLINE}"
        "và hiển thị dữ liệu chi tiết khi cháu bắt được.{SCROLL}"
        "GS. Oak: Đồng thời nó sẽ truyền dữ liệu về{NEWLINE}"
        "đây để phục vụ cho việc nghiên cứu của ta.{SCROLL}"
        "Đây là công cụ vô cùng hữu ích cho cả chuyến{NEWLINE}"
        "phiêu lưu của cháu lẫn nghiên cứu của ta!"
    ),
    66: "GS. Oak: Bây giờ ta giao nó lại cho cháu.",
    67: (
        "GS. Oak: Và cháu hãy cầm lấy những quả{NEWLINE}"
        "Poké Ball này nữa nhé."
    ),
    68: "{VAR:FF01:200}Blue: {VAR:0103:0}!{VAR:FF01:100}",
    69: (
        "Blue: Xem ra cậu đã nhận được Pokémon của{NEWLINE}"
        "mình, lại còn được ông nội trao cho cả{CLEAR}"
        "Pokédex giống hệt tớ nữa.{SCROLL}"
        "Blue: Nhưng cậu có tố chất làm Nhà huấn luyện{NEWLINE}"
        "tới đâu thì phải đấu thử mới biết được!"
    ),
    70: (
        "Blue: Hừ! Lần tới cậu sẽ không còn gặp may{NEWLINE}"
        "như thế này nữa đâu! Cứ chờ đấy!"
    ),
    71: (
        "Blue: Haha! Đúng như dự đoán, tớ mạnh hơn{NEWLINE}"
        "hẳn! Cậu còn kém xa lắm, {VAR:0103:0} ơi!{CLEAR}"
        "Tớ đi trước một bước đây!"
    ),
    72: "GS. Oak: {VAR:0103:0}!{SCROLL}",
    73: "GS. Oak: Ở bên này cơ mà!",
    74: (
        "GS. Oak: Những Pokémon dành cho cháu chọn{NEWLINE}"
        "đang đặt trên chiếc bàn này!{SCROLL}"
        "Nào, hãy tới chọn bé mà cháu thích đi!"
    ),
    75: (
        "GS. Oak: Thằng bé Blue lúc nào cũng tràn{NEWLINE}"
        "đầy năng lượng như thế.{SCROLL}"
        "{VAR:0103:0} này, cùng là Nhà huấn luyện của{NEWLINE}"
        "Thị trấn Pallet, cháu đừng chịu thua nó nhé!{SCROLL}"
        "GS. Oak: Cố gắng lên!"
    ),
    76: (
        "Blue: Xem ra cậu đã nhận được Pokémon của{NEWLINE}"
        "mình, lại còn được ông nội trao cho cả{CLEAR}"
        "Pokédex giống hệt tớ nữa.{SCROLL}"
        "Blue: Đằng nào cả hai đứa mình đều đã có{NEWLINE}"
        "Pokémon rồi, hãy cùng thực hiện điều chúng{CLEAR}"
        "ta hằng mong ước từ thuở nhỏ nào...{SCROLL}"
        "Một trận đấu Pokémon!"
    ),
    77: (
        "Blue: Chà! Không ngờ cậu cũng cừ phết đấy,{NEWLINE}"
        "{VAR:0103:0}!{CLEAR}"
        "Nhưng lần sau tớ sẽ không nương tay đâu!"
    ),
    78: (
        "Blue: Haha! Đúng là một trận đấu sảng khoái!{NEWLINE}"
        "Sau này có dịp lại so tài tiếp nhé!"
    ),
    79: (
        "Mẹo Phiêu Lưu:{NEWLINE}"
        "Thẻ Huấn Luyện Viên là giấy chứng nhận{CLEAR}"
        "danh tính của Nhà huấn luyện đi du hành{CLEAR}"
        "cùng Pokémon!{SCROLL}"
        "Nó ghi lại đủ mọi dấu mốc xảy ra trên{NEWLINE}"
        "suốt chặng đường phiêu lưu của bạn!"
    ),
    80: (
        "Mẹo Phiêu Lưu:{NEWLINE}"
        "Trong Túi Đồ có nhiều ngăn nhỏ khác nhau.{CLEAR}"
        "Tùy theo chủng loại mà các vật phẩm sẽ{CLEAR}"
        "được phân loại vào từng ngăn riêng!"
    ),
    81: (
        "Mẹo Phiêu Lưu:{NEWLINE}"
        "Pokégear có thể dùng để gọi điện thoại,{CLEAR}"
        "nghe đài phát thanh, xem bản đồ và nhiều{CLEAR}"
        "tính năng khác. Nó vô cùng tiện lợi!"
    ),
    82: (
        "Mẹo Phiêu Lưu:{NEWLINE}"
        "Khi Pokémon bắt đầu tiến hóa, hãy nhấn{CLEAR}"
        "nút B nếu muốn hủy quá trình tiến hóa."
    ),
    83: (
        "Mẹo Phiêu Lưu:{NEWLINE}"
        "Trên màn hình thông tin chỉ số của Pokémon,{CLEAR}"
        "nhấn nút L hoặc R để xem chỉ số cá thể (IV){CLEAR}"
        "và chỉ số nỗ lực (EV).{SCROLL}"
        "Mỗi chỉ số IV tối đa là 31.{SCROLL}"
        "Tổng điểm EV không vượt quá 510, và mỗi{NEWLINE}"
        "chỉ số đơn lẻ không vượt quá 255."
    ),
    84: (
        "Mẹo Phiêu Lưu:{NEWLINE}"
        "Trước khi tìm cách thu phục Pokémon,{CLEAR}"
        "tốt nhất hãy làm suy yếu thể lực của nó{CLEAR}"
        "trong trận đấu và gây thêm trạng thái bất lợi.{CLEAR}"
        "Khi đó tỷ lệ thu phục sẽ tăng lên đáng kể!"
    ),
    85: (
        "Mẹo Phiêu Lưu:{NEWLINE}"
        "Hầu hết Pokémon cùng loài đều có ngoại hình{CLEAR}"
        "giống hệt nhau.{CLEAR}"
        "Nhưng có một số cực kỳ hiếm lại mang màu{CLEAR}"
        "sắc khác biệt hoàn toàn so với đồng loại.{CLEAR}"
        "Giới nghiên cứu gọi đó là Pokémon Shiny."
    ),
    86: (
        "Nghiên cứu Biến đổi Phân bố Pokémon:{NEWLINE}"
        "Khi giao thương giữa các vùng ngày càng{CLEAR}"
        "nhộn nhịp, Pokémon vùng Hoenn nay đã xuất{CLEAR}"
        "hiện tại Kanto.{CLEAR}"
        "Theo nghiên cứu của Giáo sư Elm ở Thị trấn{CLEAR}"
        "New Bark, Pokémon vùng Sinnoh cũng đã được{CLEAR}"
        "bắt gặp tại Johto."
    ),
    87: (
        "Trên giá sách có một cuốn nhật ký nghiên cứu{NEWLINE}"
        "rất cũ viết về loài Tangela.{SCROLL}"
        "Nội dung ghi: Hôm qua, một đứa trẻ bốn tuổi{NEWLINE}"
        "ở Thị trấn Pallet đã bị Tangela kéo vào{SCROLL}"
        "bụi cỏ phía nam thị trấn.{SCROLL}"
        "Dù đội cứu hộ đã lập tức tìm kiếm, nhưng{NEWLINE}"
        "với tình hình hiện tại thì đứa bé hầu như{SCROLL}"
        "không còn cơ hội sống sót.{SCROLL}"
        "Là một Giáo sư Pokémon, tôi đã không lường{NEWLINE}"
        "trước được mối nguy hiểm tiềm ẩn cho thị trấn.{SCROLL}"
        "Tôi vô cùng tự trách và đau xót trước{NEWLINE}"
        "bi kịch thảm khốc này."
    ),
    88: (
        "Chuyên khảo Xã hội học Pokémon:{NEWLINE}"
        "Pokémon và Sản xuất Xã hội{SCROLL}"
        "Pokémon hiện đã tham gia vào mọi lĩnh vực{NEWLINE}"
        "sản xuất của xã hội loài người.{SCROLL}"
        "Cuộc sống phồn vinh hôm nay chính là thành{NEWLINE}"
        "quả hợp tác giữa con người và Pokémon.{SCROLL}"
        "Vì vậy, Nhà huấn luyện có khả năng chỉ huy{NEWLINE}"
        "Pokémon đã trở thành nghề nghiệp chủ đạo."
    ),
    89: (
        "Một tập tranh cũ kỹ. Một trong những nhân{NEWLINE}"
        "vật trong bức họa...{CLEAR}"
        "sao trông giống hệt {VAR:0103:0} thế này?!"
    ),
    98: (
        "GS. Oak: {VAR:0103:0}! Ở bên này,{NEWLINE}"
        "qua bên này đi cháu!"
    ),
    99: (
        "Giáo sư Oak đang đợi cháu đấy.{NEWLINE}"
        "Mau lại đằng kia đi."
    ),
    100: (
        "GS. Oak: À, {VAR:0103:0} tới rồi đấy ư!{NEWLINE}"
        "Lại đây nào!"
    ),
}

# ---------------------------------------------------------------------------
# 9. Bank 0435: Main Title Menu (CONTINUE / NEW GAME)
# ---------------------------------------------------------------------------
BANK_0435 = {
    0: "TIẾP TỤC",
    1: "CHƠI MỚI",
    2: "QUÀ BÍ ẨN",
    3: "KẾT NỐI POKéMON RANGER",
    4: "CHUYỂN TỪ RUBY",
    5: "CHUYỂN TỪ SAPPHIRE",
    6: "CHUYỂN TỪ LEAFGREEN",
    7: "CHUYỂN TỪ FIRERED",
    8: "CHUYỂN TỪ EMERALD",
    9: "KẾT NỐI POKéWALKER",
    10: "CÀI ĐẶT TIN NHẮN Wii",
    11: "KẾT NỐI Wii",
    12: "CÀI ĐẶT KẾT NỐI{NEWLINE}NINTENDO WI-FI",
    13: "NHÂN VẬT",
    14: "THỜI GIAN",
    15: "POKéDEX",
    16: "HUY HIỆU",
}

# ---------------------------------------------------------------------------
# 10. Bank 0194: Field X-Menu & Touch Screen Buttons
# ---------------------------------------------------------------------------
BANK_0194 = {
    0: "POKéDEX",
    1: "POKéMON",
    2: "TÚI ĐỒ",
    4: "LƯU GAME",
    5: "CÀI ĐẶT",
    6: "ĐÓNG",
    7: "TRÒ CHUYỆN",
    8: "BỎ CUỘC",
    9: "SAFARI BALL",
    10: "PARK BALL",
    11: "Còn {VAR:0133:0}",
    12: "MENU",
    13: "PHÍM BẤM",
    14: "POKéGEAR",
    15: "XE ĐẠP",
    16: "CẦN CÂU CŨ",
    17: "NÓI CHUYỆN",
    18: "KIỂM TRA",
    19: "XÁC NHẬN",
    21: "THOÁT",
    22: "CÂU CÁ",
    23: "TIẾP",
    24: "QUAY LẠI",
    25: "XÁC NHẬN",
    26: "THOÁT",
    29: "THOÁT",
    32: "BÓNG",
    34: "TRÒ CHUYỆN",
    35: "NHẬT KÝ",
}

# ---------------------------------------------------------------------------
# 11. battle_string/0003: Battle Touch Screen Buttons
# ---------------------------------------------------------------------------
BATTLE_0003 = {
    0: " ĐÁNH",
    1: "TÚI ĐỒ",
    2: "POKéMON",
    3: "CHẠY",
    4: "THÔNG TIN",
    5: "QUAY LẠI",
    11: "Đ.tính: {VAR:0100:0}",
    12: "Đồ: {VAR:0100:0}",
    13: "Còn {VAR:0100:0}",
    17: "{VAR:0205}Quên đi",
    18: "{VAR:0205}Không quên",
    19: "{VAR:0205}Có",
    20: "{VAR:0205}Không",
    21: "{VAR:0205}Đổi Pokémon",
    22: "{VAR:0205}Đấu tiếp",
}

# ---------------------------------------------------------------------------
# 12. Bank 0043: Options Menu (CÀI ĐẶT)
# ---------------------------------------------------------------------------
BANK_0043 = {
    0: "CÀI ĐẶT",
    1: "TỐC ĐỘ NHẠC",
    2: "HIỆU ỨNG ĐẤU",
    3: "KIỂU ĐẤU",
    4: "MÀN HÌNH TỰA",
    5: "NỀN TRẬN ĐẤU",
    6: "KHUNG THOẠI",
    7: "{VAR:0205}XÁC NHẬN",
    8: "{VAR:0205}THOÁT",
    9: "THƯỜNG",
    10: "1/2",
    11: "1/4",
    12: "BẬT",
    13: "TẮT",
    14: "ĐỔI",
    15: "CỐ ĐỊNH",
    16: "MỚI",
    17: "CŨ",
    18: "GEN 4",
    19: "MỚI",
    20: "GEN 5",
    **{20 + i: f"KIỂU {i}" for i in range(1, 21)},
    **{40 + i: f"KHUNG KIỂU {i}" for i in range(1, 21)},
}

# ---------------------------------------------------------------------------
# 13. Bank 0717: Trainer Card (THẺ HUẤN LUYỆN VIÊN)
# ---------------------------------------------------------------------------
BANK_0717 = {
    0: "Số ID",
    1: "TÊN",
    2: "TIỀN",
    3: "POKéDEX",
    4: "ĐIỂM",
    5: "THỜI GIAN",
    6: "BẮT ĐẦU PHIÊU LƯU",
    7: "ĐĂNG QUANG LẦN ĐẦU",
    8: "SỐ LẦN KẾT NỐI",
    9: "ĐẤU KẾT NỐI",
    10: "TRAO ĐỔI KẾT NỐI",
    14: "Quay lại",
    15: "Chạm vào Thẻ để lật mặt sau.",
    16: "Ký tên",
    17: "Ký tên lên Thẻ Huấn Luyện Viên?",
    18: "Chữ ký hiện tại sẽ bị xóa.{NEWLINE}Bạn có chắc không?",
}

# ---------------------------------------------------------------------------
# 14. Banks 0220 & 0221: Bag Pocket Names (TÚI ĐỒ)
# ---------------------------------------------------------------------------
BANK_0220 = {
    0: "VẬT PHẨM",
    1: "THUỐC MEN",
    2: "POKé BALL",
    3: "TM & HM",
    4: "TRÁI CÂY",
    5: "THƯ TỪ",
    6: "ĐỒ CHIẾN ĐẤU",
    7: "ĐỒ QUAN TRỌNG",
}

BANK_0221 = {
    0: "{VAR:FF00:2}♈{VAR:FF00:0}VẬT PHẨM",
    1: "{VAR:FF00:2}♌{VAR:FF00:0}THUỐC MEN",
    2: "{VAR:FF00:2}♎{VAR:FF00:0}POKé BALL",
    3: "{VAR:FF00:2}♊{VAR:FF00:0}TM & HM",
    4: "{VAR:FF00:2}♍{VAR:FF00:0}TRÁI CÂY",
    5: "{VAR:FF00:2}♋{VAR:FF00:0}THƯ TỪ",
    6: "{VAR:FF00:2}♏{VAR:FF00:0}ĐỒ CHIẾN ĐẤU",
    7: "{VAR:FF00:2}♉{VAR:FF00:0}ĐỒ QUAN TRỌNG",
}

# ---------------------------------------------------------------------------
# 15. Bank 0010: Bag Screen Menus & Descriptions (TÚI ĐỒ)
# ---------------------------------------------------------------------------
BANK_0010 = {
    0: "DÙNG",
    1: "VỨT BỎ",
    2: "ĐĂNG KÝ",
    3: "TRAO",
    4: "XEM NHÃN",
    5: "XÁC NHẬN",
    6: "ĐI BỘ",
    7: "HỦY",
    8: "HỦY",
    9: "ĐƯA XEM",
    11: "HỦY",
    12: "VẬT PHẨM",
    13: "THƯ TỪ",
    14: "GỬI VÀO",
    15: "GỬI VÀO",
    16: "KIỂM TRA",
    17: "KHÔNG",
    18: "BỎ CHỌN",
    34: "ĐỔI CHỖ",
    35: "Quay lại trang trước!",
    36: "Bạn muốn làm gì?",
    37: "TRAO",
    40: "UỐNG",
    42: "THOÁT",
    43: "Đã chọn {VAR:0108:0}.",
    44: "Không thể viết Thư ở đây!",
    45: "Không có Pokémon nào!",
    46: "Di chuyển {VAR:0108:0}.",
    47: "Không thể cho mang {VAR:0108:0}.",
    48: "Không thể cho mang {VAR:0108:0}{NEWLINE}ở đây!",
    49: "Gửi vào bao nhiêu{NEWLINE}{VAR:0108:0}?",
    50: "Đã gửi {VAR:0133:1}{NEWLINE}{VAR:0108:0}.",
    51: "Không thể gửi thêm nữa!",
    52: "Món đồ này rất quan trọng,{NEWLINE}không thể gửi vào!",
    53: "Vứt bỏ bao nhiêu{NEWLINE}{VAR:0108:0}?",
    54: "Đã vứt bỏ {VAR:0133:1} {VAR:0108:0}.",
    55: "Bạn có chắc muốn vứt bỏ{NEWLINE}{VAR:0134:1} {VAR:0108:0} không?",
    56: "Lời dặn của GS. Oak...{NEWLINE}{VAR:0103:0}! Mọi thứ đều có lúc,{CLEAR}có nơi thích hợp để dùng!",
    57: "Không thể xuống Xe Đạp ở đây.",
    58: "Số Xu: {VAR:0136:0}",
    59: "Đã khởi động TM.{VAR:0202:3}{VAR:0202:4}{NEWLINE}",
    60: "Đã khởi động HM.{VAR:0202:3}{VAR:0202:4}{NEWLINE}",
    61: "Bên trong chứa chiêu{NEWLINE}{VAR:0106:0}.{SCROLL}Dạy chiêu {VAR:0106:0}{NEWLINE}cho một Pokémon chứ?",
    62: "{VAR:0103:0} đã dùng{NEWLINE}{VAR:0108:1}.",
    63: "Hiệu quả của bình xịt lần trước{NEWLINE}vẫn còn tác dụng!",
    64: "{VAR:0103:0} đã dùng{NEWLINE}{VAR:0108:1}.{SCROLL}Pokémon hoang dã sẽ dễ xuất hiện hơn.",
    65: "{VAR:0103:0} đã dùng{NEWLINE}{VAR:0108:1}.{SCROLL}Pokémon hoang dã sẽ tránh xa.",
    66: "Hộp chứa đã đầy!",
    75: "CHUYỂN",
    76: "{VAR:0108:0}{NEWLINE}không thể bán được.",
    77: "{VAR:0108:0}?{NEWLINE}Bạn muốn bán bao nhiêu cái?",
    78: "Vậy tôi xin mua lại với giá{NEWLINE}${VAR:0137:0}.",
    79: "Đã bán {VAR:0108:0}{NEWLINE}và nhận được ${VAR:0137:1}.",
    80: "Tiền",
    84: "CÓ",
    85: "KHÔNG",
    86: "BÁN",
    88: "LẤY RA",
    89: "PP",
    90: "UY LỰC",
    91: "CHÍNH XÁC",
    92: "LOẠI",
    97: "Đóng Túi Đồ",
    98: "CHÔN",
    99: "MỞ",
    101: "HỆ",
    102: "Một số vật phẩm trong Túi Đồ có thể{NEWLINE}đăng ký vào phím tắt này.",
    103: "Chỉ có thể đăng ký tối đa hai vật phẩm{NEWLINE}vào phím tắt!{NEWLINE}",
    106: "Không thể dùng {VAR:0108:0}.",
    118: "Không thể dùng khi đang có người{NEWLINE}đi cùng!",
    119: "Bây giờ không phải lúc dùng thứ đó!",
    120: "Ngăn Vật Phẩm{NEWLINE}Chứa các dụng cụ hữu ích trên{NEWLINE}hành trình phiêu lưu.",
    121: "Ngăn Thuốc Men{NEWLINE}Chứa các loại thuốc hồi phục HP{NEWLINE}và PP cho Pokémon.",
    122: "Ngăn Poké Ball{NEWLINE}Chứa các loại bóng dùng để{NEWLINE}thu phục Pokémon.",
    123: "Ngăn TM & HM{NEWLINE}Chứa các đĩa kỹ năng dùng để dạy{NEWLINE}chiêu thức cho Pokémon.",
    124: "Ngăn Trái Cây{NEWLINE}Chứa các loại Trái Cây tự nhiên.",
    125: "Ngăn Thư Từ{NEWLINE}Chứa các mẫu giấy viết thư.",
    126: "Ngăn Đồ Chiến Đấu{NEWLINE}Chứa các vật phẩm hỗ trợ trực tiếp{NEWLINE}trong trận đấu.",
    127: "Ngăn Đồ Quan Trọng{NEWLINE}Chứa các vật phẩm đặc biệt không thể{NEWLINE}thiếu trên hành trình.",
    128: "DỪNG",
}

# ---------------------------------------------------------------------------
# 16. Bank 0038: Field Save Game, Item Obtained, Pokémon Center & PC
# ---------------------------------------------------------------------------
BANK_0038 = {
    0: (
        "Xin chào, mừng bạn đến với{NEWLINE}"
        "Trung tâm Pokémon.{SCROLL}"
        "Chúng tôi sẽ hồi phục sức khỏe{NEWLINE}"
        "cho các Pokémon đã thấm mệt.{SCROLL}"
        "Bạn có muốn cho Pokémon của mình{NEWLINE}"
        "nghỉ ngơi không?{VAR:0200:0}"
    ),
    1: "Vâng, xin hãy giao Pokémon cho tôi!",
    2: (
        "Cảm ơn bạn đã chờ đợi.{SCROLL}"
        "Các Pokémon của bạn đã hồi phục{NEWLINE}"
        "hoàn toàn khỏe mạnh.{SCROLL}"
    ),
    3: "Hẹn gặp lại bạn lần sau nhé!",
    11: (
        "{VAR:0103:0} không còn Pokémon nào{NEWLINE}"
        "có thể chiến đấu!{SCROLL}"
        "Trước mắt {VAR:0103:0} tối sầm lại!"
    ),
    12: "{VAR:0101:0}{NEWLINE}đã kiệt sức!",
    13: "Bạn có muốn lưu trò chơi không?{VAR:0200:0}",
    14: (
        "Đã có dữ liệu lưu trước đó.{NEWLINE}"
        "Bạn có muốn ghi đè không?{VAR:0200:0}"
    ),
    15: "Đang lưu...{NEWLINE}Vui lòng không tắt nguồn.",
    16: "{VAR:0103:0} đã lưu trò chơi.",
    17: (
        "Chú ý!!{SCROLL}"
        "Hiện đã có sẵn một bản lưu hành trình{NEWLINE}"
        "mà bạn đang chơi ở mục TIẾP TỤC!{SCROLL}"
        "Nếu lưu đè lên, toàn bộ Pokémon và{NEWLINE}"
        "vật phẩm trong bản lưu đó sẽ mất hết...{SCROLL}"
        "Bạn có thực sự muốn ghi đè không?"
    ),
    18: "Lỗi khi lưu.",
    19: "Đang lưu...{NEWLINE}Vui lòng không tắt nguồn.",
    21: "Đang lưu...{NEWLINE}Vui lòng không tắt nguồn.",
    22: "Đặt biệt danh cho{NEWLINE}{VAR:0100:0} chứ?",
    23: "{VAR:0103:0} đã giao{NEWLINE}{VAR:0108:1}!",
    25: "Nhận được {VAR:0108:0}!",
    27: "Tiếc quá!{NEWLINE}Túi Đồ đã đầy rồi...",
    28: "{VAR:0103:0} nhận được{NEWLINE}{VAR:FF00:2}{VAR:0108:1}{VAR:FF00:0}!",
    29: "{VAR:0103:0} nhận được{NEWLINE}{VAR:FF00:1}{VAR:0108:1}{VAR:FF00:0}!",
    30: (
        "{VAR:0103:0} đã cất {VAR:0108:1}{NEWLINE}"
        "vào Ngăn {VAR:FF00:2}{VAR:011F:2}{VAR:FF00:0}."
    ),
    32: "{VAR:0103:0} đã bật máy tính PC.{SCROLL}",
    33: "Truy cập vào hệ thống PC nào?{VAR:0200:0}",
    34: "Đã truy cập Hệ thống Lưu trữ{NEWLINE}Pokémon.{SCROLL}",
}

# ---------------------------------------------------------------------------
# 17. Bank 0293: Party Pokémon Menu (POKéMON)
# ---------------------------------------------------------------------------
BANK_0293 = {
    0: "XÁC NHẬN",
    1: "HỦY",
    29: "Chọn một Pokémon.",
    30: "Chọn một Pokémon.{VAR:0207}",
    31: "Chuyển đến vị trí nào?",
    32: "Trao cho Pokémon nào?",
    33: "Dùng cho Pokémon nào?",
    34: "Dạy cho Pokémon nào?",
    35: "Chọn Pokémon rồi xác nhận.",
    36: "Gửi Pokémon nào vào hộp?",
    37: "Dùng cho Pokémon nào?",
    38: "Làm gì với{NEWLINE}{VAR:0101:0}?",
    39: "Làm gì với{NEWLINE}vật phẩm đang giữ?",
    40: "Làm gì với{NEWLINE}Thư đang giữ?",
    41: "Hồi phục chiêu{NEWLINE}thức nào?",
    42: "Tăng PP cho{NEWLINE}chiêu thức nào?",
    45: "CÓ",
    46: "KHÔNG",
    49: "CÓ",
    50: "KHÔNG",
    53: (
        "{VAR:0101:0} muốn học chiêu mới{NEWLINE}"
        "{VAR:0106:1}...{VAR:0207}{SCROLL}"
        "Nhưng {VAR:0101:0} chỉ có thể nhớ{NEWLINE}"
        "tối đa 4 chiêu!{VAR:0207}{SCROLL}"
        "Quên một chiêu khác để học{NEWLINE}"
        "{VAR:0106:1} chứ?"
    ),
    54: "CÓ",
    55: "KHÔNG",
    56: "Vậy... bỏ qua không học chiêu{NEWLINE}{VAR:0106:1} nhé?",
    57: "CÓ",
    58: "KHÔNG",
    59: "{VAR:0101:0} đã bỏ qua không học{NEWLINE}{VAR:0106:1}!{VAR:0207}",
    60: "Nên quên đi chiêu{NEWLINE}thức nào đây?{VAR:0207}",
    61: (
        "1, {VAR:0201:20}2, và{VAR:0201:20}... {VAR:0201:20}... {VAR:0201:20}... Pằng!{VAR:0202:3}{VAR:0202:5}{VAR:0207}{SCROLL}"
        "{VAR:0101:0} đã quên hoàn toàn cách{NEWLINE}"
        "sử dụng {VAR:0106:1}!{VAR:0207}{SCROLL}"
        "Và tiếp theo...!{VAR:0207}"
    ),
    62: "{VAR:0101:0} đã học được chiêu mới{NEWLINE}{VAR:0106:1}!{VAR:0202:4}{VAR:0202:2}{VAR:0207}",
    63: (
        "{VAR:0101:0} và {VAR:0106:1}{NEWLINE}"
        "không tương thích!{VAR:0207}{SCROLL}"
        "Không thể học được {VAR:0106:1}!{VAR:0207}"
    ),
    64: "{VAR:0101:0} đã biết chiêu{NEWLINE}{VAR:0106:1} rồi.{VAR:0207}",
    65: "{VAR:0101:0} đã hồi phục {VAR:0134:1}{NEWLINE}điểm HP!{VAR:0207}",
    66: "{VAR:0101:0} đã hết trúng độc!{VAR:0207}",
    67: "{VAR:0101:0} đã hết bị tê liệt!{VAR:0207}",
    68: "{VAR:0101:0} đã khỏi vết bỏng!{VAR:0207}",
    69: "{VAR:0101:0} đã tan băng!{VAR:0207}",
    70: "Đã hồi phục PP!{VAR:0207}",
    71: "{VAR:0101:0} đã hồi phục thể lực!{VAR:0207}",
    72: "{VAR:0101:0} đã khỏe mạnh trở lại!{VAR:0207}",
    73: "PP của {VAR:0106:0} đã tăng lên!{VAR:0207}",
    74: "{VAR:0101:0} đã hết bị rối loạn!{VAR:0207}",
    75: "{VAR:0101:0} đã thoát khỏi mê hoặc!{VAR:0207}",
    76: "Chỉ số EV {VAR:010D:1} của{NEWLINE}{VAR:0101:0} đã tăng!{VAR:0207}",
    77: "Cần có Huy hiệu mới để dùng chiêu này{NEWLINE}ngoài trận đấu.{VAR:0207}",
    79: (
        "{VAR:0101:0} đang giữ{NEWLINE}"
        "{VAR:0108:1}.{VAR:0207}{NEWLINE}{SCROLL}"
        "Bạn có muốn đổi hai vật phẩm{NEWLINE}"
        "cho nhau không?"
    ),
    80: "CÓ",
    81: "KHÔNG",
    82: "{VAR:0101:0} không giữ vật phẩm nào!{VAR:0207}",
    83: "Đã lấy {VAR:0108:1} từ{NEWLINE}{VAR:0101:0}!{VAR:0207}",
    84: "Túi Đồ đã đầy, không thể nhận thêm!{VAR:0207}",
    85: "Đã lấy {VAR:0108:1} ra và{NEWLINE}đổi bằng {VAR:0108:2}!{VAR:0207}",
    87: "CÓ",
    88: "KHÔNG",
    90: "CÓ",
    91: "KHÔNG",
    92: "{VAR:0101:0} đã tỉnh giấc!{VAR:0207}",
    94: "CÓ",
    95: "KHÔNG",
    97: "CÓ",
    98: "KHÔNG",
    101: "Không thể dùng chiêu đó ở đây.{VAR:0207}",
    102: "Dùng cũng không có tác dụng gì.{VAR:0207}",
    107: "Đã đưa {VAR:0108:1} cho{NEWLINE}{VAR:0101:0} giữ!{VAR:0207}",
    120: "Không thể dùng thứ này cho{NEWLINE}Pokémon đó.{VAR:0207}",
    122: "CÓ",
    123: "KHÔNG",
    125: "CÓ",
    126: "KHÔNG",
    127: "Không đủ HP...{VAR:0207}",
    128: "ĐỔI CHỖ",
    129: "THÔNG TIN",
    130: "VẬT PHẨM",
    131: "THƯ TỪ",
    132: "ĐỌC",
    133: "LẤY THƯ",
    134: "CẤT HỘP",
    135: "THOÁT",
    136: "TRAO ĐỔI",
    137: "THAM GIA",
    138: "KHÔNG DỰ",
    143: "TRAO",
    144: "LẤY RA",
    149: "GẮN",
    150: "CHƯA CHỌN",
    151: "CẤM DỰ",
    152: "THỨ NHẤT",
    153: "THỨ HAI",
    154: "THỨ BA",
    155: "THỨ TƯ",
    156: "THỨ NĂM",
    157: "THỨ SÁU",
    158: "CÓ THỂ!",
    159: "KHÔNG THỂ!",
    160: "ĐÃ HỌC",
    161: "CÓ THỂ!",
    162: "KHÔNG THỂ!",
    163: "CÓ THỂ!",
    164: "KHÔNG THỂ!",
    169: "HP TỐI ĐA",
    170: "Atk",
    171: "Def",
    172: "SpAtk",
    173: "SpDef",
    174: "Speed",
    177: "{VAR:0101:0} đã lên Cấp {VAR:0134:1}!{VAR:0202:4}{VAR:0202:2}{VAR:0207}",
    178: "{VAR:0101:0} đã học được{NEWLINE}{VAR:0106:1}!{VAR:0202:4}{VAR:0202:2}{VAR:0207}",
    181: "Bây giờ không phải lúc làm điều đó!{VAR:0207}",
    186: "XÁC NHẬN",
}

# ---------------------------------------------------------------------------
# 18. Bank 0295: Pokémon Summary Screen (THÔNG TIN POKéMON)
# ---------------------------------------------------------------------------
BANK_0295 = {
    4: "Đồ giữ",
    6: "Không có",
    7: "THÔNG TIN",
    8: "Số Dex",
    10: "Loài",
    12: "Hệ",
    13: "HLV Gốc",
    15: "Số ID",
    17: "Điểm KN",
    19: "Lên cấp sau",
    23: "GHI CHÚ HLV",
    24: "{VAR:FF00:2}Kiên cường{VAR:FF00:0} (Hardy).",
    25: "{VAR:FF00:2}Cô độc{VAR:FF00:0} (Lonely).",
    26: "{VAR:FF00:2}Dũng cảm{VAR:FF00:0} (Brave).",
    27: "{VAR:FF00:2}Kiên định{VAR:FF00:0} (Adamant).",
    28: "{VAR:FF00:2}Nghịch ngợm{VAR:FF00:0} (Naughty).",
    29: "{VAR:FF00:2}Táo bạo{VAR:FF00:0} (Bold).",
    30: "{VAR:FF00:2}Ngoan ngoãn{VAR:FF00:0} (Docile).",
    31: "{VAR:FF00:2}Thong thả{VAR:FF00:0} (Relaxed).",
    32: "{VAR:FF00:2}Lém lỉnh{VAR:FF00:0} (Impish).",
    33: "{VAR:FF00:2}Bất cẩn{VAR:FF00:0} (Lax).",
    34: "{VAR:FF00:2}Nhút nhát{VAR:FF00:0} (Timid).",
    35: "{VAR:FF00:2}Vội vàng{VAR:FF00:0} (Hasty).",
    36: "{VAR:FF00:2}Nghiêm túc{VAR:FF00:0} (Serious).",
    37: "{VAR:FF00:2}Vui vẻ{VAR:FF00:0} (Jolly).",
    38: "{VAR:FF00:2}Ngây thơ{VAR:FF00:0} (Naive).",
    39: "{VAR:FF00:2}Khiêm tốn{VAR:FF00:0} (Modest).",
    40: "{VAR:FF00:2}Ôn hòa{VAR:FF00:0} (Mild).",
    41: "{VAR:FF00:2}Trầm lặng{VAR:FF00:0} (Quiet).",
    42: "{VAR:FF00:2}Hay thẹn{VAR:FF00:0} (Bashful).",
    43: "{VAR:FF00:2}Nóng vội{VAR:FF00:0} (Rash).",
    44: "{VAR:FF00:2}Điềm tĩnh{VAR:FF00:0} (Calm).",
    45: "{VAR:FF00:2}Dịu dàng{VAR:FF00:0} (Gentle).",
    46: "{VAR:FF00:2}Kiêu kỳ{VAR:FF00:0} (Sassy).",
    47: "{VAR:FF00:2}Thận trọng{VAR:FF00:0} (Careful).",
    48: "{VAR:FF00:2}Kỳ quặc{VAR:FF00:0} (Quirky).",
    49: (
        "{VAR:0133:1}/{VAR:0133:2}/20{VAR:0133:0}{NEWLINE}"
        "{VAR:FF00:2}{VAR:0104:4}{VAR:FF00:0}{NEWLINE}"
        "Gặp ở Cấp {VAR:0134:3}."
    ),
    50: (
        "{VAR:0133:1}/{VAR:0133:2}/20{VAR:0133:0}{NEWLINE}"
        "{VAR:FF00:2}{VAR:0104:4}{VAR:FF00:0}{NEWLINE}"
        "Nghe nói gặp ở{NEWLINE}"
        "Cấp {VAR:0134:3}."
    ),
    51: (
        "{VAR:0133:1}/{VAR:0133:2}/20{VAR:0133:0}{NEWLINE}"
        "{VAR:FF00:2}{VAR:0104:4}{VAR:FF00:0}{NEWLINE}"
        "Chuyển đến ở Cấp {VAR:0134:3}."
    ),
    65: "Thích đồ ăn vị {VAR:FF00:2}cay{VAR:FF00:0}.",
    66: "Thích đồ ăn vị {VAR:FF00:2}chát{VAR:FF00:0}.",
    67: "Thích đồ ăn vị {VAR:FF00:2}ngọt{VAR:FF00:0}.",
    68: "Thích đồ ăn vị {VAR:FF00:2}đắng{VAR:FF00:0}.",
    69: "Thích đồ ăn vị {VAR:FF00:2}chua{VAR:FF00:0}.",
    70: "Ăn món gì cũng ngon miệng.",
    71: "Rất ham ăn.",
    72: "Thích ngủ trưa.",
    73: "Hay ngủ gật.",
    74: "Hay bày bừa đồ đạc.",
    75: "Thích thư giãn thảnh thơi.",
    76: "Rất tự hào về sức mạnh.",
    77: "Thích quậy phá.",
    78: "Lúc nào trông cũng giận dữ.",
    79: "Thích chiến đấu.",
    80: "Nóng tính.",
    81: "Thích lấy sức đè người.",
    82: "Chịu đòn rất giỏi.",
    83: "Rất kiên trì bền bỉ.",
    84: "Có sức bền tốt.",
    85: "Có ý chí kiên cường.",
    86: "Thích chạy đua.",
    87: "Rất nhạy với âm thanh.",
    88: "Hành động hấp tấp.",
    89: "Dễ bị cuốn theo cảm xúc.",
    90: "Nhanh chân lẹ tay.",
    91: "Rất giàu trí tò mò.",
    92: "Hay bày trò tinh nghịch.",
    93: "Cẩn thận và cảnh giác.",
    94: "Hay trầm tư suy nghĩ.",
    95: "Rất chăm chỉ nghiêm túc.",
    96: "Tính tình nóng nảy.",
    97: "Hơi tự cao một chút.",
    98: "Có ý chí quyết thắng mạnh mẽ.",
    99: "Rất ghét chịu thua.",
    100: "Khá dẻo dai ngoan cường.",
    109: "CHỈ SỐ",
    110: "HP",
    111: "Atk",
    112: "Def",
    113: "SpAtk",
    114: "SpDef",
    115: "Speed",
    116: "Đặc tính",
    126: "TRẠNG THÁI",
    127: "ĐỘ BÓNG",
    128: "CHIÊU THỨC",
    129: "CHI TIẾT",
    146: "{VAR:0205}Thoát",
    147: "UY LỰC",
    148: "CHÍNH XÁC",
    149: "PHÂN LOẠI",
    152: "ĐỔI CHỖ",
    155: "XÁC NHẬN",
    156: "Chiêu thức quan trọng!{NEWLINE}Không thể quên được!",
    157: "BIỂU DIỄN",
    158: "CHI TIẾT",
    159: "XÁC NHẬN",
    160: "ĐIỂM",
    161: "QUAY LẠI",
    162: "QUAY LẠI",
    163: "XÁC NHẬN",
    164: "QUAY LẠI",
    165: "Vị yêu thích",
    166: "Thích vị {VAR:FF00:2}cay{VAR:FF00:0}",
    167: "Thích vị {VAR:FF00:2}chát{VAR:FF00:0}",
    168: "Thích vị {VAR:FF00:2}ngọt{VAR:FF00:0}",
    169: "Thích vị {VAR:FF00:2}đắng{VAR:FF00:0}",
    170: "Thích vị {VAR:FF00:2}chua{VAR:FF00:0}",
    171: "Không kén ăn",
    179: "RUY BĂNG",
    180: "CHI TIẾT",
    181: "QUAY LẠI",
    182: "Số Ruy băng:",
    187: "Tốc độ",
    188: "Sức mạnh",
    189: "Kỹ thuật",
    190: "Sức bền",
    191: "Bật nhảy",
    192: "Lá Lấp Lánh",
    193: "{VAR:0205}Quên đi!",
    194: "{VAR:0205}Đổi chỗ!",
}

# ---------------------------------------------------------------------------
# 19. Bank 0201: Blackout Messages
# ---------------------------------------------------------------------------
BANK_0201 = {
    0: (
        "{VAR:0100:0} đã kiệt sức!{SCROLL}"
        "{VAR:0103:1} không còn Pokémon nào{NEWLINE}"
        "có thể chiến đấu!{SCROLL}"
        "Đã thua trận trước{NEWLINE}"
        "Cậu bé {VAR:0103:2}...{SCROLL}"
        "{VAR:0103:1} đã đưa ${VAR:0137:3}{NEWLINE}"
        "tiền thưởng cho đối thủ.{SCROLL}"
        "... ... ... ...{SCROLL}"
        "Trước mắt {VAR:0103:1}{NEWLINE}"
        "tối sầm lại!"
    ),
    1: (
        "{VAR:0100:0} đã kiệt sức!{SCROLL}"
        "{VAR:0103:1} không còn Pokémon nào{NEWLINE}"
        "có thể chiến đấu!{SCROLL}"
        "{VAR:0103:1} hoảng hốt bỏ chạy và{NEWLINE}"
        "đánh rơi mất ${VAR:0137:3}...{SCROLL}"
        "... ... ... ...{SCROLL}"
        "Trước mắt {VAR:0103:1}{NEWLINE}"
        "tối sầm lại!"
    ),
    2: (
        "{VAR:0100:0}{NEWLINE}"
        "đã kiệt sức...{SCROLL}"
        "{VAR:0103:1} không còn Pokémon nào{NEWLINE}"
        "có thể chiến đấu!{SCROLL}"
        "{VAR:0103:1} quá choáng váng và{NEWLINE}"
        "đánh rơi mất ${VAR:0137:3}...{SCROLL}"
        "... ... ... ...{SCROLL}"
        "Trước mắt {VAR:0103:1}{NEWLINE}"
        "tối sầm lại!"
    ),
    3: (
        "{VAR:0103:0} vội vã ôm những Pokémon{NEWLINE}"
        "đã kiệt sức chạy thẳng tới{NEWLINE}"
        "Trung tâm Pokémon gần nhất để{NEWLINE}"
        "chúng không bị thương thêm..."
    ),
    4: (
        "{VAR:0103:0} vội vã ôm những Pokémon{NEWLINE}"
        "đã kiệt sức chạy thẳng về nhà{NEWLINE}"
        "để bảo vệ chúng không bị{NEWLINE}"
        "thương thêm..."
    ),
}

# Fixed-layout info panels / menus that should NOT be reflowed into 2-line dialogue boxes:
FIXED_LAYOUT_IDS = {
    "0816": set(range(0, 9)),
    "0216": set(range(7, 25)) | set(range(28, 34)) | set(range(44, 63)),
    "0246": set(range(1, 11)) | set(range(19, 31)),
    "0439": {2, 3, 4, 5},
    "0538": set(range(6, 22)),
    "0537": {9, 10, 11, 29, 30, 31},
    "0442": set(),
    "0444": {68},
    "0435": set(range(0, 21)),
    "0194": set(range(0, 37)),
    "0003": set(range(0, 23)),
    "0043": set(range(0, 61)),
    "0717": set(range(0, 19)),
    "0220": set(range(0, 8)),
    "0221": set(range(0, 8)),
    "0010": set(range(0, 43)) | {58, 75} | set(range(80, 102)) | set(range(120, 129)),
    "0293": set(range(0, 47)) | {49, 50, 54, 55, 57, 58, 80, 81, 87, 88, 90, 91, 94, 95, 97, 98} | set(range(122, 177)) | {186},
    "0295": set(range(0, 197)),
    "0201": {3, 4},
}


def rebalance_single_word_views(en: str, cat: dict, cfg: dict, narc: str, fset: dict) -> str:
    """If a {CLEAR} or {SCROLL} view has a single orphan word that finishes the previous line's
    sentence, move the last word of the previous line across the break so the orphan has company."""
    import re
    lim = cat.get("prompt_px", cat["line_px"]) if "{VAR:0200:" in en else cat["line_px"]
    font = cat.get("font", 1)

    def px(text):
        return qa.tm.measure_lines(qa.NONPRINT_RE.sub("", text).strip(), font, cfg, narc, "max", fset)[0]["px"]

    parts = re.split(r"(\{(?:SCROLL|CLEAR|NEWLINE)\})", en)
    # Iteratively check pairs of segments separated by {CLEAR} or {SCROLL}
    changed = True
    while changed:
        changed = False
        for i in range(2, len(parts), 2):
            brk = parts[i - 1]
            if brk not in ("{CLEAR}", "{SCROLL}"):
                continue
            cur_seg = parts[i]
            # Check if cur_seg is the last line of its view (followed by end or {SCROLL}/{CLEAR})
            next_brk = parts[i + 1] if i + 1 < len(parts) else None
            if next_brk == "{NEWLINE}":
                continue
            words = [t for t in cur_seg.split(" ") if qa._is_word(t)]
            if len(words) != 1:
                continue
            prev_seg = parts[i - 2]
            tail = qa.tm.visible_text(qa.NONPRINT_RE.sub("", prev_seg)).rstrip()
            if not tail or tail[-1] in qa.VIEW_SENTENCE_END:
                continue
            pw = [t for t in prev_seg.split(" ") if t]
            if len([t for t in pw if qa._is_word(t)]) >= 2:
                moved = pw[-1]
                new_prev = " ".join(pw[:-1])
                new_cur = moved + " " + cur_seg.lstrip(" ")
                if px(new_cur) <= lim:
                    parts[i - 2] = new_prev
                    parts[i] = new_cur
                    changed = True
                    break
    return "".join(parts)


def wrap_vi_dialogue(vi_text: str, c: str, cfg: dict, narc: str, fset: dict) -> str:
    """Wrap each {SCROLL} page independently so {SCROLL} page breaks (and speaker switches) are never stripped."""
    has_prompt = "{VAR:0200:" in vi_text
    if has_prompt:
        cats = dict(cfg["categories"])
        cats[c] = dict(cats[c], line_px=cats[c].get("prompt_px", 195))
        use_cfg = dict(cfg, categories=cats)
    else:
        use_cfg = cfg

    pages = vi_text.split("{SCROLL}")
    wrapped_pages = []
    for p in pages:
        if not p:
            wrapped_pages.append("")
        else:
            wp = qa.wrap(
                p,
                "",
                category=c,
                mode="scroll",
                reflow=True,
                narc=narc,
                cfg=use_cfg,
                fset=fset,
                which="max",
            )
            wrapped_pages.append(wp)
    res = "{SCROLL}".join(wrapped_pages)
    return rebalance_single_word_views(res, cfg["categories"][c], cfg, narc, fset)


def apply_bank(bank_num: str, translations: dict[int, str], narc_sub: str = "a027"):
    import re
    src_path = WORK_DIR / "translate" / "banks_en_backup" / narc_sub / f"{bank_num}.json"
    dst_path = WORK_DIR / "translate" / "banks" / narc_sub / f"{bank_num}.json"
    data = json.loads((dst_path if dst_path.exists() else src_path).read_text(encoding="utf-8"))
    cfg = qa.tm.load_config()
    fset = qa.tm.font_set()
    catname = qa.bank_category(data, cfg)
    scat = qa.string_categories(data, cfg)
    fixed_ids = FIXED_LAYOUT_IDS.get(bank_num, set())

    for entry in data["strings"]:
        sid = entry["id"]
        if sid not in translations:
            continue
        vi_text = qa.normalize_punct(translations[sid])
        vi_text = re.sub(r" +(\{VAR:0200:)", r"\1", vi_text)
        c = entry.get("category") or scat.get(sid) or catname
        if sid not in fixed_ids and c in ("dialogue", "battle"):
            vi_text = wrap_vi_dialogue(vi_text, c, cfg, data["narc"], fset)
            vi_text = re.sub(r" +(\{VAR:0200:)", r"\1", vi_text)
        entry["en"] = vi_text
        entry["origin"] = "agent"

    dst_path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Updated {narc_sub}/{dst_path.name}: {len(translations)} strings translated.")


def inject_vi_test_rom(banks: list[tuple[str, dict[int, str], str]]):
    import struct
    import ndspy.code
    import msgtool as m

    rom_path = WORK_DIR / "rom" / "origin_hg_v4.0.3_vi_test.nds"
    charmaps = [
        str(TOOLS_DIR / "charmap_en.tsv"),
        str(TOOLS_DIR / "charmaps" / "charmap_zh_xzonn_gen4.tsv"),
    ]
    cm = m.Charmap.load(charmaps)
    rom = m.load_rom(rom_path)

    narc_paths = {
        "a027": m.MSG_NARC_PATH,
        "battle_string": "battle/string/battle_string.narc",
    }
    narcs = {k: m.Narc.parse(m.get_file(rom, p)) for k, p in narc_paths.items()}

    total_strings_patched = 0
    for bnum, trans, narc_sub in banks:
        bank_no = int(bnum)
        ws_path = WORK_DIR / "translate" / "banks" / narc_sub / f"{bnum}.json"
        ws_data = json.loads(ws_path.read_text(encoding="utf-8"))
        ws_map = {e["id"]: e["en"] for e in ws_data["strings"] if e["id"] in trans}

        narc = narcs[narc_sub]
        bank_obj = m.bank_to_json(bank_no, narc.files[bank_no], cm)
        for s_entry in bank_obj["strings"]:
            sid = s_entry["id"]
            if sid in ws_map:
                s_entry["text"] = ws_map[sid]
                s_entry.pop("raw_hex", None)
                total_strings_patched += 1
        narc.files[bank_no] = m.json_to_bank(bank_obj, cm)

    target_narc_sizes = {
        "a027": 8767050,
        "battle_string": 268040,
    }
    for k, p in narc_paths.items():
        built = narcs[k].build()
        target_sz = target_narc_sizes.get(k, 0)
        if target_sz and len(built) < target_sz:
            built = built + b"\xFF" * (target_sz - len(built))
        m.set_file(rom, p, built)

    # Also patch the 3 outfit chooser labels in overlay 58 (+0x7E0, +0x7F2, +0x804)
    ovs = ndspy.code.loadOverlayTable(rom.arm9OverlayTable, lambda i, f: bytes(rom.files[f]))
    fid58 = ovs[58].fileID
    ov58 = bytearray(rom.files[fid58])
    for off, label in ((0x7E0, "Bộ đồ 1"), (0x7F2, "Bộ đồ 3"), (0x804, "Bộ đồ 2")):
        units = m.encode_text(label, cm)  # 7 chars + 0xFFFF = 8 u16s
        assert len(units) <= 9, f"{label} exceeds 9 u16 slot"
        padded = units + [0xFFFF] * (9 - len(units))
        ov58[off : off + 18] = struct.pack("<9H", *padded)
    rom.files[fid58] = bytes(ov58)

    rom.saveToFile(str(rom_path))
    print(f"Saved Vietnamese test ROM to {rom_path.resolve()} ({total_strings_patched} strings injected + overlay58).")

    # Verify round-trip and decode back from the saved ROM
    rom_check = m.load_rom(rom_path)
    for k, p in narc_paths.items():
        raw_narc = m.get_file(rom_check, p)
        parsed = m.Narc.parse(raw_narc)
        assert parsed.build() == raw_narc, f"NARC container round-trip mismatch on {p}"
    for bnum, trans, narc_sub in banks:
        bank_no = int(bnum)
        ws_path = WORK_DIR / "translate" / "banks" / narc_sub / f"{bnum}.json"
        ws_data = json.loads(ws_path.read_text(encoding="utf-8"))
        ws_map = {e["id"]: e["en"] for e in ws_data["strings"] if e["id"] in trans}
        parsed = m.Narc.parse(m.get_file(rom_check, narc_paths[narc_sub]))
        dec_obj = m.bank_to_json(bank_no, parsed.files[bank_no], cm)
        for s_entry in dec_obj["strings"]:
            sid = s_entry["id"]
            if sid in ws_map:
                assert m.encode_text(s_entry["text"], cm) == m.encode_text(ws_map[sid], cm), (
                    f"Mismatch in {narc_sub}/{bnum} #{sid}"
                )
    print("Verification PASSED: AllNARCs and Vietnamese banks round-trip and decode 100% identically!")


def main():
    banks = [
        ("0816", BANK_0816, "a027"),
        ("0216", BANK_0216, "a027"),
        ("0246", BANK_0246, "a027"),
        ("0439", BANK_0439, "a027"),
        ("0538", BANK_0538, "a027"),
        ("0537", BANK_0537, "a027"),
        ("0442", BANK_0442, "a027"),
        ("0444", BANK_0444, "a027"),
        ("0435", BANK_0435, "a027"),
        ("0194", BANK_0194, "a027"),
        ("0043", BANK_0043, "a027"),
        ("0717", BANK_0717, "a027"),
        ("0220", BANK_0220, "a027"),
        ("0221", BANK_0221, "a027"),
        ("0010", BANK_0010, "a027"),
        ("0038", BANK_0038, "a027"),
        ("0293", BANK_0293, "a027"),
        ("0295", BANK_0295, "a027"),
        ("0201", BANK_0201, "a027"),
        ("0003", BATTLE_0003, "battle_string"),
    ]
    for bnum, trans, narc_sub in banks:
        apply_bank(bnum, trans, narc_sub)
    inject_vi_test_rom(banks)


if __name__ == "__main__":
    main()
