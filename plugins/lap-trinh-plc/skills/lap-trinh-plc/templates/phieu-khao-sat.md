# PHIẾU KHẢO SÁT MÁY

Hỏi theo từng nhóm, mỗi lần 3–6 câu, kèm gợi ý mặc định. ★ = bắt buộc phải có câu trả lời trước khi viết Bản yêu cầu.
Ghi câu trả lời thẳng vào `YEU-CAU.md`.

## A. Tổng quan
- ★ A1. Máy làm gì? Sản phẩm vào → ra thế nào? (kể từng bước như kể cho thợ mới)
- ★ A2. PLC: hãng, model đầy đủ trên tem. Ngõ ra rơ-le hay transistor? Có module mở rộng không?
- ★ A3. HMI: có không, model gì? Ai dùng (công nhân / kỹ thuật)?
- A4. Máy mới hay sửa/chuyển máy cũ? Có chương trình cũ, sơ đồ điện cũ không?
- A5. Năng suất cần bao nhiêu sản phẩm/phút? (để biết có cần đếm nhanh, phát xung nhanh không)

## B. Thiết bị vào / ra
- ★ B1. Danh sách nút nhấn, công tắc: tên, thường hở (NO) hay thường đóng (NC).
- ★ B2. Danh sách cảm biến: loại (quang, tiệm cận, từ xi lanh, encoder…), **NPN hay PNP**, nguồn 24 V lấy từ đâu.
- ★ B3. Danh sách cơ cấu: motor (contactor / biến tần / servo / step), van xi lanh (đơn / kép, 24 VDC hay 220 VAC), đèn, còi. Dòng tải mỗi cái.
- B4. Xi lanh có mấy cảm biến (đầu, cuối)?
- B5. Biến tần / servo: hãng, model, điều khiển bằng gì (chân I/O, xung, RS485)?
- B6. Analog: tín hiệu gì (0–10 V, 4–20 mA), dải đo, cần độ chính xác bao nhiêu?

## C. Cách chạy
- ★ C1. Các chế độ: Tự động / Bằng tay / Từng bước? Chuyển chế độ bằng gì?
- ★ C2. Trình tự tự động, từng bước: làm gì → chờ gì → sang bước nào. Thời gian mỗi bước.
- ★ C3. Bấm Dừng giữa chu trình: dừng ngay, hay làm hết chu trình rồi dừng?
- C4. Chạy tay: những nút nào, cho phép chạy cơ cấu nào, giữ khóa liên động nào?
- C5. Đếm: đếm gì, đủ bao nhiêu thì làm gì, có nhớ khi mất điện không, ai được xóa?
- C6. Về gốc / điểm 0: có không, làm khi nào?

## D. An toàn (người làm nghề phải hỏi, khách hay quên)
- ★ D1. Nút dừng khẩn: ở đâu, mấy nút, đi dây cắt nguồn cơ cấu nào? (đề nghị: NC, cắt cứng)
- ★ D2. Nhả dừng khẩn xong máy làm gì? (đề nghị: đứng yên, chờ Start)
- ★ D3. Mất điện giữa chu trình, có điện lại: máy làm gì? (đề nghị: đứng yên, chờ Start; thông số và sản lượng còn nhớ)
- D4. Có cửa che, rèm an toàn, công tắc hành trình không?
- D5. Cơ cấu nào nguy hiểm khi chạy sai (dao, ép, nâng)? Cần khóa chéo gì?

## E. Báo lỗi
- ★ E1. Những lỗi cần báo: kẹt xi lanh (sau bao lâu?), quá tải motor, mất cảm biến, lỗi biến tần, lỗi truyền thông…
- E2. Báo bằng gì: đèn, còi (liên tục / ngắt quãng), dòng chữ trên HMI?
- E3. Reset lỗi bằng nút nào? Lỗi nào phải xử lý xong mới reset được?

## F. HMI (nếu có)
- F1. Mấy trang? Trang vận hành cần thấy gì, bấm gì?
- F2. Thông số nào cho chỉnh, dải min–max, đơn vị (giây, 0,1 giây, mm…)?
- F3. Có cần mật khẩu cho trang cài đặt không?
- F4. Màu, ngôn ngữ trên màn (tiếng Việt có dấu được trên TouchWin).

## G. Bàn giao
- G1. Khách cần nhận: file chương trình, bảng đấu dây, hướng dẫn nạp, checklist chạy thử?
- G2. Phần mềm khách đang có (XDPPro bản mấy, GX Works2…)?
