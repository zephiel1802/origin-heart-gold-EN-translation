#!/usr/bin/env python3
"""
Unify NPC dialogues across banks in a027 to use consistent neutral 'cậu - tôi' (or 'cậu - tớ' for peers/rivals),
eliminating jarring hierarchical pronouns (anh/chị/em/chú/bác/cháu) when addressing the player,
and eliminating all slashes like 'anh/chị', 'chú/cô'.
"""

import json
from pathlib import Path
import sys

sys.path.append("work/tools")
import msgtool as m

REPLACEMENTS = {
    # === Bank 0038: Nurse Joy ===
    (38, 0): "Xin chào, chào mừng cậu đến với Trung tâm{NEWLINE}Pokémon.{SCROLL}Tôi sẽ hồi phục sức khỏe cho{NEWLINE}các Pokémon đã thấm mệt.{SCROLL}Cậu có muốn cho Pokémon của mình{NEWLINE}nghỉ ngơi không?{VAR:0200:0}",
    (38, 1): "Vâng, cậu hãy giao Pokémon cho tôi nhé!",
    (38, 2): "Cảm ơn cậu đã chờ đợi.{SCROLL}Các Pokémon của cậu đã hồi phục hoàn{NEWLINE}toàn khỏe mạnh.{SCROLL}",
    (38, 3): "Hẹn gặp lại cậu lần sau nhé!",
    (38, 4): "Xin chào, chào mừng cậu đến Trung tâm{NEWLINE}Pokémon.{SCROLL}Tôi sẽ hồi phục Pokémon mệt mỏi của cậu{NEWLINE}về trạng thái khỏe mạnh.{SCROLL}Cậu có muốn...{SCROLL}",
    (38, 5): "Th-thẻ HLV đó!{SCROLL}Màu đó! Và bao nhiêu ngôi sao!{SCROLL}Tôi từng thấy nhiều HLV cấp cao{NEWLINE}rồi...{SCROLL}Nhưng cậu là người đầu tiên, {VAR:0103:0},{NEWLINE}có thẻ tuyệt như Thẻ Đen đó!{SCROLL}Nào, hãy để Pokémon của {VAR:0103:0} nghỉ{NEWLINE}ngơi thật tốt!{VAR:0200:0}",
    (38, 6): "Rất vui gặp lại cậu, {VAR:0103:0}! Cậu muốn{NEWLINE}như thường lệ, đúng không?{VAR:0200:0}",
    (38, 7): "Vậy hãy giao chúng cho tôi!",
    (38, 8): "Cảm ơn cậu đã chờ.",
    (38, 9): "Hẹn gặp lại cậu nhé!",
    (38, 10): "Pokémon cậu gửi cho tôi dường như đã{NEWLINE}nhiễm một loại virus.{SCROLL}Tôi không rõ chi tiết, nhưng có vẻ đó là{NEWLINE}một dạng sống nhỏ bé bám vào Pokémon.{SCROLL}Pokémon dễ huấn luyện hơn khi nó bám{NEWLINE}vào.",
    (38, 82): "Chào buổi sáng! Chào mừng cậu đến{NEWLINE}Trung tâm Pokémon.{SCROLL}Tôi sẽ hồi phục sức khỏe cho{NEWLINE}Pokémon mệt mỏi của cậu.{SCROLL}Cậu có muốn cho Pokémon nghỉ ngơi{NEWLINE}không?{VAR:0200:0}",
    (38, 83): "Xin chào, chào mừng cậu đến Trung{NEWLINE}tâm Pokémon.{SCROLL}Tôi sẽ hồi phục sức khỏe cho{NEWLINE}Pokémon mệt mỏi của cậu.{SCROLL}Cậu có muốn cho Pokémon nghỉ ngơi{NEWLINE}không?{VAR:0200:0}",

    # === Bank 0053: Ghost girl in Lavender Town ===
    (53, 129): "Ơ? Cậu... cậu thấy được tôi sao?{SCROLL}Vui quá! Cuối cùng cũng có người thấy{NEWLINE}được tôi! Tôi không còn cảm thấy cô{CLEAR}đơn nữa rồi.{SCROLL}Cậu đừng đi! Chơi với tôi một lát nhé,{NEWLINE}làm ơn?",
    (53, 135): "Cảm ơn cậu. Vui thật đấy!{SCROLL}Cậu nhận cái này nhé.",
    (53, 214): "Để cảm ơn cậu đã chơi với tôi, tôi có thể{NEWLINE}dạy Pokémon của cậu chiêu Curse.{SCROLL}Nó hoạt động hoàn toàn khác nhau tùy{NEWLINE}theo hệ của Pokémon!{SCROLL}Cậu có muốn học không?{SCROLL}",

    # === Bank 0060: Bugsy & kid ===
    (60, 84): "Bugsy: {VAR:0103:0}, cậu đến dự Cuộc thi{NEWLINE}Bắt Bọ à?{SCROLL}Tôi đã thắng cuộc thi này nhiều lần nên{NEWLINE}sẽ không tham gia.{SCROLL}Bugsy: Cuộc thi phải mai mới bắt đầu. Hôm{NEWLINE}nay còn thời gian, hay mình chụp chung{CLEAR}một tấm ở đây nhé?",
    (60, 85): "Bugsy: {VAR:0103:0}, cậu đến dự Cuộc thi{NEWLINE}Bắt Bọ à?{SCROLL}Tôi đã thắng cuộc thi này nhiều lần nên{NEWLINE}sẽ không tham gia.{SCROLL}Bugsy: Cuộc thi phải mai mới bắt đầu. Hôm{NEWLINE}nay còn thời gian, hay mình chụp chung{CLEAR}một tấm ở đây nhé?",
    (60, 90): "Hì hì, cảm ơn cậu.{SCROLL}Nhưng một khi mẹ tớ bắt đầu nghi ngờ, mẹ{NEWLINE}tưởng tượng đủ thứ chuyện.{SCROLL}Tớ không biết giải thích với mẹ thế{NEWLINE}nào...",

    # === Bank 0071 & 0080: Molly ===
    (71, 1): "Molly: Cháu xin lỗi vì đã làm mọi người{NEWLINE}phiền lòng nhiều. Từ giờ cháu sẽ học hỏi{CLEAR}từ các nhà nghiên cứu ở đây trong lúc{CLEAR}chờ bố, để một ngày nào đó có thể trở{CLEAR}thành chuyên gia giống bố.",
    (71, 2): "Molly: Cháu xin lỗi vì đã làm mọi người{NEWLINE}phiền lòng nhiều. Từ giờ cháu sẽ học hỏi{CLEAR}từ các nhà nghiên cứu ở đây trong lúc{CLEAR}chờ bố, để một ngày nào đó có thể trở{CLEAR}thành chuyên gia giống bố.",
    (80, 58): "Molly: Đủ rồi, xin đừng làm bố bị thương{NEWLINE}nữa!",
    (80, 64): "Molly: Cháu xin lỗi mọi người. Chỉ vì Molly{NEWLINE}ích kỷ nên mọi người mới phải chiến đấu{CLEAR}với bố Entei.",
    (80, 89): "Molly: Cảm ơn cậu.",
    (80, 90): "Molly: Cảm ơn cậu.",

    # === Bank 0081: Sammy (young Oak) ===
    (81, 0): "Sammy: Celebi bị thương khá nặng rồi.{NEWLINE}Có cách nào giúp chữa trị cho nó không?",
    (81, 23): "Sammy: Và cảm ơn Nhà Vô Địch nữa, vì đã{NEWLINE}giúp chữa trị cho Celebi. Cảm ơn cả hai{CLEAR}người rất nhiều!",
    (81, 24): "Sammy: Và cảm ơn Nhà Vô Địch nữa, vì đã{NEWLINE}giúp chữa trị cho Celebi. Cảm ơn cả hai{CLEAR}người rất nhiều!",

    # === Bank 0084: Lostelle on Three Island ===
    (84, 74): "Chào cậu. Tôi nhớ là mình đang chơi với{NEWLINE}Hypno. Sao cậu lại đột nhiên xuất hiện ở{CLEAR}đây? Hypno biến thành cậu rồi à? Hay{CLEAR}thật đấy!",
    (84, 75): "Chào cậu. Tôi nhớ là mình đang chơi với{NEWLINE}Hypno. Sao cậu lại đột nhiên xuất hiện ở{CLEAR}đây? Hypno biến thành cậu rồi à? Hay{CLEAR}thật đấy!",
    (84, 77): "Ồ, thì ra là vậy. Cảm ơn cậu nhé.",
    (84, 78): "Ồ, thì ra là vậy. Cảm ơn cậu nhé.",
    (84, 82): "Tôi làm bố lo lắng sao? Hức... Tôi xin lỗi.{NEWLINE}Cậu làm ơn đưa tôi về Đảo Three nhé,{CLEAR}tôi muốn gặp bố.",
    (84, 83): "Tôi làm bố lo lắng sao? Hức... Tôi xin lỗi.{NEWLINE}Cậu làm ơn đưa tôi về Đảo Three nhé,{CLEAR}tôi muốn gặp bố.",

    # === Bank 0103: Fan ===
    (103, 11): "{VAR:0103:0}! Cho tôi xin chữ ký được{NEWLINE}không?!",
    (103, 12): "{VAR:0103:0}! Cho tôi xin chữ ký được{NEWLINE}không?!",
    (103, 21): "Đúng, đúng, đúng! Sách cũng ghi như{NEWLINE}vậy! Nhà Vô Địch hiểu biết rộng thật đấy!",

    # === Bank 0113: Kid trainer ===
    (113, 73): "Sammy: A! Chị là Kiểm Lâm viên! Hôm qua{NEWLINE}tôi mới gặp chị mà. Sao hôm nay chị... lại{CLEAR}già đi nhiều vậy?",
    (113, 142): "Chào cậu! Đây là Spinarak tôi vừa bắt{NEWLINE}được. Chúng tôi chưa từng chiến đấu cạnh{CLEAR}nhau. Cậu sẽ là đối thủ đầu tiên của chúng{CLEAR}tôi chứ?",
    (113, 146): "Cậu mạnh quá! Chúng tôi hoàn toàn không{NEWLINE}địch nổi. Nhưng dù thua, tôi nghĩ Spinarak{CLEAR}có rất nhiều tiềm năng. Tôi sẽ cùng nó{CLEAR}huấn luyện để mạnh hơn!",

    # === Bank 0121: Ice Path ===
    (121, 113): "*Hức hức*... Cậu ơi, tôi vẫn còn trẻ lắm!{NEWLINE}Tôi không muốn cứ thế già đi rồi chết{CLEAR}đâu! *Hức hức*... Có cách nào cứu tôi{CLEAR}không?!",
    (121, 114): "*Hức hức*... Cậu ơi, tôi vẫn còn trẻ lắm!{NEWLINE}Tôi không muốn cứ thế già đi rồi chết{CLEAR}đâu! *Hức hức*... Có cách nào cứu tôi{CLEAR}không?!",

    # === Bank 0124: Crystal & Yellow ===
    (124, 92): "Crystal: Xin lỗi nhé, lỗi tại bạn của tớ{NEWLINE}quá bất cẩn.",
    (124, 99): "Crystal: Gold lúc nào cũng lao tới mà{NEWLINE}không nhìn trước ngó sau. Xin lỗi Lance,{CLEAR}đã để anh phải chê cười rồi.",
    (124, 152): "Yellow: Nhờ có {VAR:0103:0}, tớ mới có thể{NEWLINE}vững bước trên con đường HLV. Tớ vẫn luôn{CLEAR}xem cậu là mục tiêu phấn đấu!",
    (124, 153): "Yellow: Nhờ có {VAR:0103:0}, tớ mới có thể{NEWLINE}vững bước trên con đường HLV. Tớ vẫn luôn{CLEAR}xem cậu là mục tiêu phấn đấu!",
    (124, 158): "Yellow: Hì hì, cảm ơn {VAR:0103:0} đã công nhận{NEWLINE}tớ. Được thi đấu với cậu ở đây tớ thật{CLEAR}sự vui lắm!",
    (124, 159): "Yellow: Hì hì, cảm ơn {VAR:0103:0} đã công nhận{NEWLINE}tớ. Được thi đấu với cậu ở đây tớ thật{CLEAR}sự vui lắm!",

    # === Bank 0126: Silver & Crystal ===
    (126, 81): "Silver: Chuyện đó... là do tớ chưa hiểu{NEWLINE}chuyện. Vừa rồi {VAR:0103:0} đã thay tớ nói đỡ{CLEAR}trước mặt Thủ lĩnh Gym Blue...",
    (126, 85): "Silver: C-cảm ơn {VAR:0103:0}! T-tớ sẽ dùng cả{NEWLINE}tính mạng để bảo vệ cậu!",
    (126, 143): "Crystal: Phù... Cảm ơn cậu đã đến giúp,{NEWLINE}{VAR:0103:0}! Có cậu cùng sát cánh chiến đấu{CLEAR}thật sự an tâm hơn hẳn, nếu không tớ bị{CLEAR}bọn chúng bao vây mất rồi.",
    (126, 152): "Crystal: Tớ nhớ lần đầu gặp cậu ở Cherrygrove,{NEWLINE}khi cậu trò chuyện sôi nổi với bọn trẻ ở{CLEAR}viện mồ côi về hành trình của mình...",
    (126, 156): "Crystal: Cảm ơn lời khen của cậu... Thật ra,{NEWLINE}khi đồng hành cùng cậu, tớ luôn cảm nhận{CLEAR}được bầu nhiệt huyết ấm áp như ánh dương.",

    # === Bank 0130: Cynthia, Joy, Yellow ===
    (130, 6): "Cynthia: Ồ, là {VAR:0103:0} đây mà!{CLEAR}Tôi rất vui khi được gặp cậu ở đây!{SCROLL}Cynthia: Tôi đang quan sát đám sâu bọ{NEWLINE}cùng một người bắt bọ ở Viridian Forest.{CLEAR}Những con bọ này trông rất khỏe mạnh!",
    (130, 73): "{VAR:0103:0}: Joy, một nhóm người mặc đồ đen{NEWLINE}tự xưng là Đội Rocket đã cướp một con{CLEAR}Eevee bị thương! Tôi nghĩ bọn chúng ở phía{CLEAR}trước, để tôi đuổi theo chúng!",
    (130, 75): "{VAR:0103:0}: Không được, sao tôi có thể giương{NEWLINE}mắt nhìn Eevee bị thương rơi vào tay kẻ{CLEAR}xấu chứ. Cứ giao cho tôi, tôi sẽ mang nó{CLEAR}về an toàn!",
    (130, 80): "Nurse Joy: Hì hì, tôi nói hơi nhiều rồi.{NEWLINE}Dù sao hôm nay cũng nhờ có cậu giúp đỡ,{CLEAR}hẹn gặp lại cậu nhé! Chúc cậu trở thành{CLEAR}một Nhà huấn luyện thật mạnh mẽ!",
    (130, 103): "Yellow: {VAR:0103:0}! Tớ không ngờ cậu lại đến{NEWLINE}đây! Vừa rồi thật sự cảm ơn cậu rất{CLEAR}nhiều.",
    (130, 104): "Yellow: {VAR:0103:0}! Tớ không ngờ cậu lại đến{NEWLINE}đây! Vừa rồi thật sự cảm ơn cậu rất{CLEAR}nhiều.",
    (130, 109): "{VAR:0103:0}: Tôi hiểu cậu muốn bảo vệ Pokémon,{NEWLINE}nhưng ngoài kia có những kẻ xấu như Đội{CLEAR}Rocket. Cậu nên cẩn thận hơn.",

    # === Bank 0142: Hide and seek kid ===
    (142, 29): "Cậu ơi, tôi đang chơi trốn tìm với bạn,{NEWLINE}nhưng hang tối quá tôi không thấy rõ.{SCROLL}Cậu giúp tôi tìm họ được không? Làm ơn{NEWLINE}tìm bốn người bạn đang trốn giúp tôi với.",
    (142, 30): "Cậu ơi, tôi đang chơi trốn tìm với bạn,{NEWLINE}nhưng hang tối quá tôi không thấy rõ.{SCROLL}Cậu giúp tôi tìm họ được không? Làm ơn{NEWLINE}tìm bốn người bạn đang trốn giúp tôi với.",
    (142, 31): "Cậu giỏi quá! Cậu nhìn thấu cả những lớp{NEWLINE}cải trang siêu đỉnh đó!{SCROLL}Cảm ơn cậu đã giúp tôi. Đây, cậu nhận món{NEWLINE}quà này nhé!",
    (142, 32): "Cậu giỏi quá! Cậu nhìn thấu cả những lớp{NEWLINE}cải trang siêu đỉnh đó!{SCROLL}Cảm ơn cậu đã giúp tôi. Đây, cậu nhận món{NEWLINE}quà này nhé!",
    (142, 33): "Đó là một cái đĩa lạ tôi nhặt được khi{NEWLINE}chơi trong hang. Mong nó giúp được cậu!",
    (142, 34): "Đó là một cái đĩa lạ tôi nhặt được khi{NEWLINE}chơi trong hang. Mong nó giúp được cậu!",

    # === Bank 0240: Delivery man ===
    (240, 22): "Nhân viên giao hàng đang giữ quá nhiều{NEWLINE}quà cho cậu rồi!{SCROLL}Vui lòng gặp nhân viên tại bất kỳ Cửa{NEWLINE}hàng Pokémon nào để nhận bớt quà nhé.",

    # === Bank 0250, 0252, 0255: S.S. Aqua Teddiursa Girl & Grandfather ===
    (250, 17): "Cảm ơn cậu đã giúp đỡ và bảo vệ chúng{NEWLINE}tôi suốt chặng đường!",
    (250, 18): "Cảm ơn cậu đã giúp đỡ và bảo vệ chúng{NEWLINE}tôi suốt chặng đường!",
    (252, 92): "Cậu ơi, Pokémon của cậu cũng mạnh đúng{NEWLINE}không? Cậu sẽ tham gia đấu Pokémon chứ?",
    (252, 93): "Cậu ơi, Pokémon của cậu cũng mạnh đúng{NEWLINE}không? Cậu sẽ tham gia đấu Pokémon chứ?",
    (252, 117): "Cậu ơi! Cậu ơi!",
    (252, 118): "Cậu ơi! Cậu ơi!",
    (252, 122): "Cảm ơn cậu đã tìm Teddiursa giúp tôi!{SCROLL}Khi lớn lên, tôi muốn trở thành Nhà huấn{NEWLINE}luyện luôn giúp đỡ mọi người như cậu!",
    (252, 123): "Cảm ơn cậu đã tìm Teddiursa giúp tôi!{SCROLL}Khi lớn lên, tôi muốn trở thành Nhà huấn{NEWLINE}luyện luôn giúp đỡ mọi người như cậu!",
    (255, 1): "Hức... Teddiursa của tôi không chịu ăn món{NEWLINE}nào trên tàu cả, tôi sợ nó sẽ ốm mất.{SCROLL}Chắc chắn Teddiursa sẽ chịu ăn nếu có{NEWLINE}chút Honey tự nhiên.{SCROLL}Cậu ơi, cậu làm ơn đến bếp hỏi xem có{NEWLINE}Honey không? Làm ơn!",
    (255, 2): "Hức... Teddiursa của tôi không chịu ăn món{NEWLINE}nào trên tàu cả, tôi sợ nó sẽ ốm mất.{SCROLL}Chắc chắn Teddiursa sẽ chịu ăn nếu có{NEWLINE}chút Honey tự nhiên.{SCROLL}Cậu ơi, cậu làm ơn đến bếp hỏi xem có{NEWLINE}Honey không? Làm ơn!",
    (255, 12): "Oa! Cậu cho tôi Honey sao? Cảm ơn cậu{NEWLINE}nhiều lắm!",
    (255, 13): "Oa! Cậu cho tôi Honey sao? Cảm ơn cậu{NEWLINE}nhiều lắm!",
    (255, 16): "Lần này thật sự cảm ơn cậu nhiều lắm.{NEWLINE}Nếu không có cậu, Teddiursa có thể đã đói{CLEAR}suốt chuyến đi rồi.",
    (255, 17): "Lần này thật sự cảm ơn cậu nhiều lắm.{NEWLINE}Nếu không có cậu, Teddiursa có thể đã đói{CLEAR}suốt chuyến đi rồi.",
    (255, 19): "Oa! Nghe vui quá! Nhanh lên, chúng ta{NEWLINE}mau đến bữa tiệc đi thôi!",
    (255, 20): "Oa! Nghe vui quá! Nhanh lên, chúng ta{NEWLINE}mau đến bữa tiệc đi thôi!",
    (255, 29): "Cậu nhìn kìa, chú này dùng được chiêu{NEWLINE}Flamethrower đấy!",
    (255, 30): "Cậu nhìn kìa, chú này dùng được chiêu{NEWLINE}Flamethrower đấy!",
    (255, 57): "Cảm ơn cậu đã cho Honey, Teddiursa của{NEWLINE}tôi thích lắm!",
    (255, 58): "Cảm ơn cậu đã cho Honey, Teddiursa của{NEWLINE}tôi thích lắm!",

    # === Bank 0312: Kids ===
    (312, 20): "Cậu ơi, dạy tôi cách bắt Pokémon với!{SCROLL}Tôi cũng muốn làm bạn với Pokémon!",
    (312, 29): "Cảm ơn cậu! Chúng ta sẽ mãi là bạn thân!",
    (312, 30): "Cảm ơn cậu! Tôi sẽ chăm sóc Ratty thật tốt!",
    (312, 33): "A! Cậu ơi, đợi tôi với!",
    (312, 34): "A! Cậu ơi, đợi tôi với!",

    # === Bank 0374: Route 32 Pokémon Center ===
    (374, 17): "Joy: Ồ! Cậu... cậu là Nhà Vô Địch Liên{NEWLINE}minh! Tôi không ngờ cậu lại đến một nơi hẻo{CLEAR}lánh thế này!",
    (374, 18): "{VAR:0103:0}: Tôi bắt gặp một Igglybuff bị{NEWLINE}thương nặng trên Tuyến đường 32, nhờ cô{CLEAR}chữa trị cho nó với!",
    (374, 20): "{VAR:0103:0}: Tôi chỉ tình cờ đi ngang qua{NEWLINE}trong chuyến hành trình, không ngờ lại gặp{CLEAR}cảnh bão tố như vậy.",
    (374, 21): "Nhà Vô Địch {VAR:0103:0}, các bệnh nhân ở đây{NEWLINE}gần như đã được chăm sóc xong rồi. Xin hãy{CLEAR}dẫn chúng tôi đến chỗ Pokémon bị thương!",
    (374, 48): "Joy: Cảm ơn Nhà Vô Địch. Nhờ có cậu và{NEWLINE}vài Nhà huấn luyện tốt bụng giúp đỡ,{CLEAR}Trung tâm Pokémon đã vượt qua khó khăn!",
    (374, 49): "Joy: Ồ? Còn một Pokémon nữa bị thương{NEWLINE}vì bão sao? Vậy thì dẫn tôi đến xem nào.",
    (374, 56): "Joy: Cảm ơn cậu đã giúp đỡ, Nhà Vô Địch.{NEWLINE}Giờ tất cả Pokémon bị thương trong bão{CLEAR}đều đã an toàn.",
    (374, 58): "Joy: Tất cả là nhờ Nhà Vô Địch của Liên{NEWLINE}Đoàn, {VAR:0103:0}, đã đến báo cho tôi kịp{CLEAR}thời!",
    (374, 59): "Joy: Nếu Pokémon của cậu cần nghỉ ngơi{NEWLINE}sau chuyến hành trình, tôi rất sẵn lòng{CLEAR}chăm sóc chúng!",

    # === Bank 0377: Hoenn kids (Ruby) ===
    (377, 30): "Đưa Potion cho người này?",
    (377, 161): "Ruby: Tụi tớ đi trước đây! Cảm ơn cậu đã{NEWLINE}ra tay giúp đỡ lúc nãy nhé!",

    # === Bank 0441: Biker island ===
    (441, 155): "Tôi đã chơi rất vui ở Đảo Sáu đấy!{NEWLINE}Cảm ơn cậu đã đưa tôi về nhé. Tôi muốn{CLEAR}tặng cậu món quà này!",
    (441, 156): "Tôi đã chơi rất vui ở Đảo Sáu đấy!{NEWLINE}Cảm ơn cậu đã đưa tôi về nhé. Tôi muốn{CLEAR}tặng cậu món quà này!",

    # === Bank 0457: Slashes ===
    (457, 40): "Hả? Cậu cũng không biết sao?",
    (457, 61): "Hừm, tôi không nghĩ vậy. Cậu nói nghe{NEWLINE}không đúng lắm.",
    (457, 64): "Này, cậu muốn nghe nữa không?{VAR:0200:0}",
    (457, 65): "Này, cậu muốn nghe nữa không?{VAR:0200:0}",
    (457, 66): "Dạo này anh trai tôi cứ lén viết gì đó.{NEWLINE}Cậu nghĩ đó là gì?{SCROLL}",
    (457, 71): "Dạo này anh trai tôi cứ thẫn thờ một{NEWLINE}mình. Cậu nghĩ tại sao?{SCROLL}",
    (457, 76): "Cậu nghĩ tôi và em trai tôi có ý nghĩa{NEWLINE}gì trong cuộc đời anh trai tôi?{SCROLL}",

    # === Bank 0484: Celadon City & Skitty girl ===
    (484, 52): "Từ tiếng bước chân vội vã đó, tôi tưởng{NEWLINE}cậu là con trai.{SCROLL}Nhưng cậu là con gái!{SCROLL}Nếu muốn thách đấu Tiểu thư Erika,{NEWLINE}trước tiên hãy trả lời tôi một câu. Cậu{CLEAR}có thích nước hoa không?",
    (484, 57): "Ôi trời, đừng nói vậy! Mùi hương dễ chịu{NEWLINE}khiến con gái nữ tính hơn nhiều.{SCROLL}Nói tôi nghe, cậu thật sự thích nước{NEWLINE}hoa, đúng không?",
    (484, 62): "Ồ, một cô gái thách đấu. Tôi rất muốn{NEWLINE}để cậu qua luôn...{SCROLL}Nhưng để giảm bớt gánh nặng thách đấu{NEWLINE}cho Tiểu thư Erika, tôi phải kiểm tra sức{CLEAR}mạnh của cậu trước khi cậu đối mặt với{CLEAR}cô ấy. Được chứ?",
    (484, 68): "Ha ha! Vậy là cậu biết Tiểu thư Erika{NEWLINE}mạnh thế nào.{SCROLL}Được lắm, lần này tôi sẽ đặc cách. Vào{NEWLINE}đi.",
    (484, 121): "Ồ? Cậu muốn biết về Nhà Sưu Tầm à? Vậy{NEWLINE}thì cậu tìm đúng người rồi.{SCROLL}Hồi tôi còn nghiện Game Corner, nhân viên{NEWLINE}ở đó bảo tôi Lawrence có biệt danh.{SCROLL}Họ gọi ông ta là Nhà Sưu Tầm.{SCROLL}Nghe nói ông ta có biệt danh đó vì luôn{NEWLINE}mua đủ loại Pokémon quý hiếm.",
    (484, 124): "Cậu có biết không? Eevee có thể tiến{NEWLINE}hóa thành Leafeon nếu dùng Leaf Stone{CLEAR}lên nó!{SCROLL}Và cậu có thể mua hòn đá đó ở Celadon{NEWLINE}Department Store.{SCROLL}Tiếc là tôi không có Eevee...",
    (484, 134): "Vào những ngày nắng, Pokémon hệ Grass{NEWLINE}có thể biến năng lượng mặt trời thành{CLEAR}của mình.{SCROLL}Nếu cậu cũng thích Pokémon hệ Grass,{NEWLINE}hãy dùng TM này để dạy chúng tận dụng{CLEAR}năng lượng mặt trời!",
    (484, 139): "Cảm ơn cậu đã tặng con tôi búp bê đuôi{NEWLINE}đó. Nó thích lắm.{SCROLL}Nó còn nói sẽ noi gương cậu, cố gắng{NEWLINE}trở thành một Nhà huấn luyện Pokémon{CLEAR}tài giỏi!",
    (484, 141): "Ồ, cậu có một Fluffy Tail kìa!{SCROLL}Cậu cho tôi được không? Skitty của tôi{NEWLINE}thích thứ đó lắm!",
    (484, 142): "Cảm ơn cậu! Tôi đã muốn cái này từ lâu{NEWLINE}lắm rồi!",
    (484, 143): "Cảm ơn cậu! Tôi đã muốn cái này từ lâu{NEWLINE}lắm rồi!",
    (484, 144): "Skitty của tôi vừa học được chiêu vỗ tay{NEWLINE}để làm đối thủ giật mình!{SCROLL}Cậu có muốn Pokémon của cậu học chiêu{NEWLINE}đó không?",
    (484, 145): "Skitty của tôi vừa học được chiêu vỗ tay{NEWLINE}để làm đối thủ giật mình!{SCROLL}Cậu có muốn Pokémon của cậu học chiêu đó{NEWLINE}không?",
    (484, 146): "Cậu không muốn học sao...? Nhưng đó{NEWLINE}là chiêu vui lắm mà.",
    (484, 161): "Cậu cũng đến thách đấu Celadon Gym à?{NEWLINE}Mời vào.",

    # === Bank 0529: Nurse Joy ===
    (529, 48): "Joy: Không. Tôi muốn cậu nghĩ đến an toàn{NEWLINE}của mình, đừng đi sâu vào để đối đầu{CLEAR}với Đội Rocket nữa.",
    (529, 53): "Joy: Khi gặp cậu ở Thành phố Viridian, tôi{NEWLINE}đã nghĩ cậu là một tân binh đầy tiềm{CLEAR}năng. Sau đó ở Mt. Moon và Tàu S.S. Anne,{CLEAR}cậu đều thể hiện rất xuất sắc.",
    (529, 75): "{VAR:0103:0}: Cô nhắc tôi mới nhớ, chúng ta{NEWLINE}đã gặp nhau rất nhiều lần. Nhưng từ sau sự{CLEAR}kiện Tàu S.S. Anne, tôi không còn gặp lại{CLEAR}cô nữa.",
    (529, 76): "Joy: Cậu lo lắng cho tôi sao? Tôi vui lắm.{NEWLINE}Vậy nên hôm nay thấy cậu gặp hiểm nguy,{CLEAR}tôi cũng không thể khoanh tay đứng nhìn.",

    # === Bank 0539: Sabrina ===
    (539, 1): "Sabrina: Cậu có vẻ đang ngâm mình rất{NEWLINE}thoải mái nhỉ.",
    (539, 3): "{VAR:0103:0}: Sabrina, cô có muốn ngâm suối{NEWLINE}nước nóng tuyệt vời này không?",
    (539, 6): "{VAR:0103:0}: Haha, cảm ơn Sabrina nhé. Suối{NEWLINE}nóng trên Mt. Silver tuyệt thật đấy, cô{CLEAR}cũng ngâm thêm một lát đi.",
    (539, 30): "{VAR:0103:0}: Tôi sẽ ổn thôi. Tôi cũng đã{NEWLINE}mạnh hơn trước nhiều rồi. Hai người hãy tập{CLEAR}trung băng bó vết thương đi, phần còn lại{CLEAR}cứ giao cho tôi.",

    # === Bank 0541: Sabrina & Yellow ===
    (541, 77): "Sabrina: Đừng căng thẳng.{SCROLL}Trên đường đi, cậu thấy tin tức về việc{NEWLINE}{VAR:0103:0} bị thương, vì lo lắng cho cậu{CLEAR}ấy nên mới tới đây đúng không?",
    (541, 78): "Sabrina: Đừng căng thẳng.{SCROLL}Trên đường đi, cậu thấy tin tức về việc{NEWLINE}{VAR:0103:0} bị thương, vì lo lắng cho cậu{CLEAR}ấy nên mới tới đây đúng không?",
    (541, 99): "Yellow: Nhưng tớ thấy mình có làm gì{NEWLINE}đâu...",

    # === Bank 0545: Kids asking story ===
    (545, 21): "Cậu ơi, cậu kể cho chúng tôi nghe chuyện{NEWLINE}về cậu và {VAR:0100:1} đi!",
    (545, 23): "Cậu ơi, cậu kể cho chúng tôi nghe chuyện{NEWLINE}về cậu và {VAR:0100:1} đi!",
    (545, 58): "Cậu là Nhà Vô Địch Liên Minh thật sao?!{NEWLINE}Vậy Pokémon của cậu hẳn hiếm hơn Slugma{CLEAR}nhiều. Khi nào rảnh, cậu mang vài con đến{CLEAR}cho chúng tôi xem với nhé!",
    (545, 59): "Cậu là Nhà Vô Địch Liên Minh thật sao?!{NEWLINE}Vậy Pokémon của cậu hẳn hiếm hơn Slugma{CLEAR}nhiều. Khi nào rảnh, cậu mang vài con đến{CLEAR}cho chúng tôi xem với nhé!",

    # === Bank 0551: Primo ===
    (551, 17): "Primo: ...Ồ? Nói được câu đó, chứng tỏ{SCROLL}cậu không phải người tầm thường.{SCROLL}Cậu là HLV đúng không? Vậy thì với mối{NEWLINE}quan hệ của tôi, tôi có thể mang lại cho{CLEAR}cậu chút điều bất ngờ đấy.",
    (551, 21): "Hừm...{SCROLL}Cậu có thể cho tôi biết cậu thích kiểu{NEWLINE}Nhà huấn luyện nào nhất không?{SCROLL}",
    (551, 25): "Hãy nói chuyện với tôi lần nữa nếu cậu{NEWLINE}muốn chia sẻ kiểu Nhà huấn luyện cậu thích.{CLEAR}Tôi rất sẵn lòng lắng nghe!",
    (551, 26): "Cậu... trước đây từng bị nhận nhầm thành{NEWLINE}{VAR:010E:0} chưa?{SCROLL}Trông tôi cũng hơi giống các Nhà huấn{NEWLINE}luyện khác đấy chứ.",

    # === Bank 0552: Cynthia ===
    (552, 92): "Cynthia: {VAR:0103:0}, hiếm khi tới Kanto,{NEWLINE}tôi muốn ghé thăm trường học một chút.{CLEAR}Nơi này vẫn giống hệt như bốn năm trước,{CLEAR}thật đáng hoài niệm.",
    (552, 94): "Cynthia: Cậu muốn thi đấu Đơn hay Đôi?",
    (552, 163): "{VAR:0103:0}: Xin chào MC. Chúng tôi nghe nói{NEWLINE}ở đây có cuộc thi Đấu Đôi, hiện tại còn{CLEAR}đăng ký được không?",

    # === Bank 0556: Kids ===
    (556, 5): "Cậu là Nhà Vô Địch Liên Minh phải không?{NEWLINE}Chắc chắn cậu có cách đối phó Đội Rocket{CLEAR}đúng không?",
    (556, 6): "Cậu là Nhà Vô Địch Liên Minh phải không?{NEWLINE}Chắc chắn cậu có cách đối phó Đội Rocket{CLEAR}đúng không?",

    # === Bank 0559: Bugsy ===
    (559, 8): "Bugsy: A, {VAR:0103:0}, cuối cùng cậu cũng{NEWLINE}đến! Từ khi thấy cậu thi đấu ở Hội nghị{CLEAR}Indigo, tôi đã luôn mong có cơ hội được so{CLEAR}tài với cậu.",
    (559, 9): "Bugsy: A, {VAR:0103:0}, cuối cùng cậu cũng{NEWLINE}đến! Từ khi thấy cậu thi đấu ở Hội nghị{CLEAR}Indigo, tôi đã luôn mong có cơ hội được so{CLEAR}tài với cậu.",

    # === Bank 0572: Silver ===
    (572, 31): "Silver: Hừ. Xem ra cậu vẫn còn kém{NEWLINE}Green một chút.",
    (572, 53): "Silver: Green ơi, tớ tìm thấy một mẩu{NEWLINE}giấy vo tròn trong thùng rác. Trông còn{CLEAR}mới lắm, trên đó ghi một dãy số, cậu{CLEAR}xem thử đi.",
    (572, 96): "Silver: Green ơi, một cầu thang dẫn xuống{NEWLINE}dưới vừa xuất hiện ở đây. Chúng ta xuống{CLEAR}đó xem thử đi.",
    (572, 107): "Silver: Green ơi, tớ nhớ Archer từng dùng{NEWLINE}thiết bị Persian này để chụp ảnh tớ.{CLEAR}Để tớ thử dịch chuyển nó xem.",

    # === Bank 0573: Balloon kid ===
    (573, 73): "Hả? Cậu tặng bong bóng cho tôi sao?{SCROLL}Cảm ơn cậu nhiều nhé!",
    (573, 74): "Đây là Fashion Case để cảm ơn cậu!",
    (573, 90): "Chào cậu, tôi đã thấy cậu trên TV! Cậu{NEWLINE}là anh hùng đã đánh đuổi Đội Rocket ở{CLEAR}Kanto.",
    (573, 92): "Khi lớn lên, tôi cũng muốn trở thành anh{NEWLINE}hùng trừng trị kẻ xấu giống như cậu!",

    # === Bank 0575: Budew girl ===
    (575, 13): "Tôi đã xem bói ở Nhà Tiên Tri Pokémon,{NEWLINE}và bà lão ở đó nói Budew là Pokémon hợp{CLEAR}với tôi nhất.{SCROLL}Nhưng Budew rất hiếm ở Johto, và tôi{NEWLINE}không biết bắt nó ở đâu. Cậu ơi, nếu cậu{CLEAR}có Budew, cậu có thể đổi lấy Ditto của tôi{CLEAR}không?",
    (575, 14): "Cậu cũng không có Budew sao? Quả nhiên{NEWLINE}Budew là Pokémon hiếm gặp mà.",

    # === Bank 0582: Saffron hero NPC ===
    (582, 60): "Cậu không phải là {VAR:0103:0}, người hùng{NEWLINE}đã cứu thành phố Saffron sao? Tôi rất vui{CLEAR}vì đã gặp cậu ở đây.{SCROLL}Cậu có thể giúp tôi đuổi bọn đua xe trên{NEWLINE}Đảo Ba không? Làm ơn!",
    (582, 63): "Cậu không phải là Nhà Vô Địch Liên Đoàn{NEWLINE}{VAR:0103:0} sao? Tôi rất vui vì đã gặp{CLEAR}cậu ở đây.{SCROLL}Cậu có thể giúp tôi đuổi bọn đua xe trên{NEWLINE}Đảo Ba không? Làm ơn!",
    (582, 64): "Cảm ơn cậu đã giúp đuổi bọn đua xe trên{NEWLINE}Đảo Ba. Cậu đã giúp chúng tôi tránh{CLEAR}được bao nhiêu rắc rối.",

    # === Bank 0603: Kids arguing beasts ===
    (603, 30): "Ồ, có một Nhà huấn luyện đi ngang qua{NEWLINE}đây kìa. Hãy để cậu ấy phân xử xem con{CLEAR}nào mạnh nhất!",
    (603, 31): "Ồ, có một Nhà huấn luyện đi ngang qua{NEWLINE}đây kìa. Hãy để cậu ấy phân xử xem con{CLEAR}nào mạnh nhất!",
    (603, 34): "Này cậu ơi, chúng tôi đang tranh cãi xem{NEWLINE}trong ba dã thú huyền thoại, con nào mạnh{CLEAR}nhất. Cậu nói xem là con nào đi?",
    (603, 35): "Này cậu ơi, chúng tôi đang tranh cãi xem{NEWLINE}trong ba dã thú huyền thoại, con nào mạnh{CLEAR}nhất. Cậu nói xem là con nào đi?",
    (603, 48): "Đồ ngốc, đừng để người này lừa! Cậu ta{NEWLINE}còn chẳng biết các dã thú huyền thoại mạnh{CLEAR}thế nào!",
    (603, 49): "Đồ ngốc, đừng để người này lừa! Cậu ta{NEWLINE}còn chẳng biết các dã thú huyền thoại mạnh{CLEAR}thế nào!",

    # === Bank 0616: Silver ===
    (616, 75): "Silver: Thôi mà Green... Em không giỏi{NEWLINE}làm mấy trò xấu hổ như thế đâu.",

    # === Bank 0627: Yellow ===
    (627, 166): "Yellow: {VAR:0103:0}, thật tiếc vì năm ngoái{NEWLINE}tớ không thể thách đấu cậu ở Đại hội{CLEAR}Indigo. Nên năm nay tớ muốn thử sức lại ở{CLEAR}Đại hội Silver!",
    (627, 167): "Yellow: {VAR:0103:0}, thật tiếc vì năm ngoái{NEWLINE}tớ không thể thách đấu cậu ở Đại hội{CLEAR}Indigo. Nên năm nay tớ muốn thử sức lại ở{CLEAR}Đại hội Silver!",
}

def main():
    print(f"Total replacements defined: {len(REPLACEMENTS)}")
    
    # Load charmap
    cm = m.Charmap.load([Path("work/tools/charmap_en.tsv")])
    
    # Validate encoding for every replacement
    for (bnum, sid), text in REPLACEMENTS.items():
        try:
            enc = m.encode_text(text, cm)
        except Exception as e:
            print(f"Error encoding ({bnum:04d}, {sid}): {e}")
            sys.exit(1)
            
    print("All replacement strings encoded cleanly with charmap_en.tsv!")
    
    # Group replacements by bank
    banks = {}
    for (bnum, sid), text in REPLACEMENTS.items():
        banks.setdefault(bnum, {})[sid] = text
        
    # Apply to JSON files
    for bnum, str_map in sorted(banks.items()):
        p = Path(f"work/translate/banks/a027/{bnum:04d}.json")
        if not p.exists():
            print(f"Error: file not found {p}")
            continue
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
            
        count = 0
        for s in data["strings"]:
            sid = s["id"]
            if sid in str_map:
                s["en"] = str_map[sid]
                count += 1
                
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
        print(f"Updated Bank {bnum:04d}: {count} strings modified.")
        
    print("Completed updating all target banks!")

if __name__ == "__main__":
    main()
