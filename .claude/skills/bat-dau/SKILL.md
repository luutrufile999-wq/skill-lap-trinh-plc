---
name: bat-dau
description: Màn hình bắt đầu của Bộ lập trình PLC. Dùng khi người dùng gõ "bắt đầu", "bat dau", "start", "/bat-dau", hoặc mở phiên mới và chào hỏi / chưa nói muốn làm gì. Tự kiểm máy, tự thử công cụ, liệt kê dự án đang dở, rồi đưa danh sách việc để chọn.
---

# BẮT ĐẦU

Làm đúng thứ tự, không hỏi lại trước khi chạy bước 1.

## 1. Tự kiểm tra (chạy ngay)

```
python .claude/skills/lap-trinh-plc/scripts/bat_dau.py
```
- Lệnh `python` không có: thử `py -3 .claude/skills/lap-trinh-plc/scripts/bat_dau.py`.
- Cả hai đều không có: báo khách cần cài Python một lần (mất ~3 phút):
  `winget install Python.Python.3.12` trong PowerShell, hoặc tải ở python.org và **tick "Add python.exe to PATH"**; cài xong đóng và mở lại Claude. Chưa có Python vẫn tư vấn được, nhưng phải nói rõ: **code sẽ chưa qua soát lỗi và mô phỏng**.
- KẾT LUẬN "CẦN XỬ LÝ TRƯỚC": giải thích từng việc bằng lời dễ hiểu, hướng dẫn cách xử lý.
- Thiếu công cụ đọc PDF: chỉ nhắc nhẹ, chưa cần cài ngay (chỉ cần khi dùng manual).

## 2. Chào và báo kết quả — NGẮN

Không dán nguyên kết quả lệnh. Viết kiểu:

> **Bộ lập trình PLC** (bản x.y.z) — máy đã sẵn sàng ✓
> Công cụ tự kiểm: soát lỗi + PLC ảo chạy đúng trên 2 chương trình mẫu.
> Hỗ trợ: Xinje XD/XL, Mitsubishi FX3U, FX3U Trung Quốc (KW3U); màn HMI Xinje TouchWin.

## 3. Đưa danh sách việc (đánh số, khách chỉ cần gõ số)

1. **Viết chương trình cho máy mới** — kể máy làm gì, em hỏi thêm rồi viết
2. **Chuyển chương trình** FX3U (GX Works2) ↔ Xinje (XDPPro)
3. **Kiểm tra / sửa chương trình có sẵn** — gửi file hoặc dán code, hoặc kể máy đang bị gì
4. **Làm màn HMI** Xinje TouchWin cho chương trình đã có
5. **Làm tiếp dự án đang dở** — chỉ hiện khi `du-an/` có dự án; liệt kê tên + đang ở bước nào
6. **Xem ví dụ mẫu** — máy băng tải đẩy thùng: đủ hồ sơ từ khảo sát tới bàn giao, có báo cáo trực quan và bảng điều khiển ảo để bấm thử
7. **Quản lý manual** — thêm file manual có sẵn, tải từ trang hãng, tra cứu

Kết thúc bằng: "Anh/chị chọn số, hoặc cứ kể luôn máy cần làm."

## 4. Khi khách chọn

Dùng skill `lap-trinh-plc` và làm theo `references/quy-trinh-chuyen-gia.md` của skill đó, vào đúng bước:

| Chọn | Vào |
|---|---|
| 1 | Bước 1 Tiếp nhận (tạo `du-an/<ten-may>/` sau khi biết tên máy) |
| 2 | Bước 1, đánh dấu "chuyển đổi", xin file cũ; đọc `references/chuyen-doi-fx3u-xinje.md` |
| 3 | Chạy `kiem_tra.py` (và `mo_phong.py` nếu đủ thông tin) trên code khách gửi, báo lỗi dễ hiểu trước, rồi mới hỏi thêm |
| 4 | Bước 7 HMI; cần chương trình PLC + file `.xjp` mẫu của khách |
| 5 | Đọc `YEU-CAU.md`, `NHAT-KY.md` của dự án, tóm tắt đang ở đâu, làm tiếp — không hỏi lại điều đã chốt |
| 6 | Tóm tắt `examples/bang-tai-day-thung/`: yêu cầu → bảng I/O → code → 6 kịch bản. Tạo báo cáo `bao_cao_html.py … --luu du-an/_vi-du/bang-tai-bao-cao.html` (bản Xinje hoặc FX3U theo PLC khách quan tâm; KHÔNG ghi vào `.claude/`), đưa đường dẫn. Hỏi khách có muốn bấm thử không → chạy NỀN `bang_dieu_khien.py` với chương trình, io, kịch bản của ví dụ; gợi ý: bấm Start, đập dừng khẩn giữa chừng, bấm Mất điện, chọn "Phát lại kịch bản". Xem xong thì tắt |
| 7 | `references/tai-lieu-manual.md` |
