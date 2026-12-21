# PHIẾU KHẢO SÁT MÁY → BẢN ĐẶC TẢ (DAC-TA.md)

Hỏi theo từng nhóm, **mỗi lần 3–6 câu**, mỗi câu có **gợi ý mặc định** và lý do ngắn. Ghi câu trả lời **thẳng vào mục tương ứng của `DAC-TA.md`** ngay trong lúc hỏi.
★ = bắt buộc có câu trả lời của khách (không được tự cho là "không" hay "theo mặc định" khi khách chưa nói).
Khách trả lời "theo gợi ý" → chỉ chốt các câu ĐÃ có gợi ý. Câu ★ chưa có gợi ý → hỏi lại riêng.
Điều gì AI tự giả định → ghi **mục 13** trạng thái `CHỜ`, hỏi ngay ở tin nhắn kế.

## Đợt 1 — Tổng quan (→ mục 1, 2)
- ★ Máy làm gì? Sản phẩm vào → qua những công đoạn nào → ra đâu? (kể như kể cho thợ mới) → 2.1
- ★ PLC: hãng, **model đầy đủ trên tem** (ví dụ XD3-16T-E, FX3U-32MT/ES). Không đọc được → xin ảnh tem. → 1
- ★ **Có màn HMI không? Model gì?** (không có gợi ý mặc định — phải hỏi) → 1, 11
- ★ Máy mới hay sửa / chuyển máy cũ? Có chương trình cũ, sơ đồ điện cũ không? → 1
- Năng suất cần bao nhiêu sản phẩm / phút? → 2.2
- ★ Những điều anh/chị muốn máy **luôn** làm hoặc **không bao giờ** làm? (ví dụ "không có chai thì không ép") → 2.4

## Đợt 2 — Thiết bị (→ mục 3, io.csv)
- ★ Nút nhấn, công tắc: tên, thường hở (NO) hay thường đóng (NC). *Gợi ý: Start NO, Stop NC, dừng khẩn nấm NC.*
- ★ Cảm biến: loại (quang, tiệm cận, từ xi lanh, encoder…), **NPN hay PNP** (phải khớp kiểu ngõ vào PLC), 24 V.
- ★ Cơ cấu: motor (contactor / biến tần / servo / step), van (đơn / kép, 24 VDC hay 220 VAC), đèn, còi; dòng tải từng cái. *Gợi ý: van 24 VDC qua rơ-le trung gian, có diode.*
- Xi lanh có mấy cảm biến (đầu, cuối)?
- Biến tần / servo: hãng, model, điều khiển bằng gì (chân I/O, xung, RS485)?
- Analog: tín hiệu gì (0–10 V, 4–20 mA), dải đo?

## Đợt 3 — Chế độ và chu trình (→ mục 5, 6)
- ★ **Có chế độ chạy tay không?** Chạy tay được bấm gì, vẫn giữ khóa liên động nào? → 5
- ★ Chuyển chế độ bằng gì (công tắc, nút HMI)? → 5.1
- ★ Chu trình tự động từng bước: làm gì → chờ gì → sang bước nào; thời gian mỗi bước; quá bao lâu thì báo lỗi. → 6 (bảng bước)
- ★ **Có đếm sản phẩm không?** Đủ bao nhiêu thì làm gì, có nhớ khi mất điện không, ai được xóa? → 6, 10
- Về gốc / điểm 0: có không, làm khi nào? → 7

## Đợt 4 — Tình huống đặc biệt và an toàn (→ mục 7, 8) — người làm nghề phải hỏi, khách hay quên
- ★ Bấm Stop giữa chu trình: dừng ngay, hay làm hết chu trình rồi dừng? *Gợi ý: làm hết sản phẩm đang làm rồi dừng (trừ khi dừng giữa chừng nguy hiểm hơn).*
- ★ Nút dừng khẩn ở đâu, mấy nút, cắt cứng nguồn cơ cấu nào? *Gợi ý: nấm NC, 2 tiếp điểm, một cắt nguồn van / contactor, một về PLC.*
- ★ Nhả dừng khẩn: *gợi ý: máy đứng yên, chờ Reset rồi Start.*
- ★ Mất điện giữa chu trình, có điện lại: *gợi ý: đứng yên chờ Start; nhớ thông số và sản lượng.* Nhớ những gì?
- ★ Cơ cấu nào nguy hiểm (ép, dao, nâng, kẹp)? Có cửa che, rèm, hai tay không? Cần khóa chéo gì?
- Cảm biến hỏng / cơ cấu kẹt: báo sau bao lâu, máy dừng ở đâu?

## Đợt 5 — Báo lỗi và thông số (→ mục 9, 10)
- ★ Những lỗi cần báo (kẹt, quá tải, mất cảm biến, lỗi biến tần…). Báo bằng gì: **đèn / còi / chữ trên HMI**? Còi kêu liên tục hay ngắt quãng?
- ★ Reset lỗi bằng nút nào? Lỗi nào phải hết nguyên nhân mới reset được?
- Thông số cho chỉnh: tên, đơn vị (giây, 0,1 giây, mm…), min–max, mặc định, có nhớ khi mất điện, **ai được sửa**? Không có HMI → thông số cố định trong chương trình (ghi rõ ở mục 10).

## Đợt 6 — HMI (→ mục 11, chỉ khi có HMI)
- Mấy trang? Trang vận hành cần thấy gì, bấm gì? Trang cài đặt có mật khẩu không?
- Tiếng Việt có dấu trên màn (TouchWin hiện được).

## Đợt 7 — Nghiệm thu (→ mục 12)
- AI tự đề xuất danh sách tiêu chí từ mục 2.4, 6, 7, 9 (chạy bình thường, dừng khẩn, từng lỗi, mất điện, chạy tay, mỗi nguyên tắc của khách); hỏi khách: "Còn tình huống nào anh/chị muốn em thử thêm không?"
