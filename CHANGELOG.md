# Nhật ký thay đổi

## 0.3.1 — 19/12/2026

- Mô phỏng trực quan **chỉ làm khi khách đồng ý**: chương trình của khách kiểm đạt xong, AI báo kết quả rồi hỏi khách muốn xem báo cáo, bảng điều khiển ảo, cả hai, hay không cần. Không chọn thì không tạo gì (nguyên tắc bắt buộc số 7 trong `SKILL.md`, bước 6.4 của quy trình).
- Mục 6 "Xem ví dụ mẫu" ở màn bắt đầu chỉ tóm tắt ví dụ, không tự tạo giao diện.
- Bàn giao: báo cáo trực quan chỉ kèm theo khi khách đã chọn xem.

## 0.3.0 — 19/12/2026 (giao diện mô phỏng trực quan)

- **Báo cáo trực quan** `bao_cao_html.py`: một file `.html` tự chứa (không cần mạng): kết luận, soát lỗi, từng kịch bản với các bước và thời điểm, **biểu đồ thời gian** (ngõ vào/ra, HMI, thông số, bước máy, timer có đường chạy so với giá trị đặt, counter, thanh ghi), rê chuột xem giá trị, kéo để phóng to, vạch đỏ chỗ không đạt, dải vàng mất điện, bảng tín hiệu, chương trình tô dòng có lỗi/cảnh báo, in ra PDF. Xem được trên điện thoại.
- **Bảng điều khiển ảo** `bang_dieu_khien.py`: trang trên trình duyệt (chỉ máy này vào được) chạy đúng PLC ảo của `mo_phong.py` theo thời gian thật. Nút nhấn / công tắc / nút dừng khẩn NC / tiếp điểm NC, ô nhập thông số (kiểm số nguyên và tầm 16/32 bit), đèn ngõ ra theo màu, timer/counter có thanh chạy (báo "chưa đặt" khi giá trị đặt = 0), bước máy, biểu đồ thời gian trực tiếp, nhật ký. Tạm dừng, chạy từng vòng quét, tốc độ ×0,1–×10 (máy không theo kịp thì báo), Mất điện, Nạp lại, bật/tắt mô hình máy, **phát lại từng kịch bản**. Bấm chuột nhanh vẫn giữ nút tối thiểu `NHAN_MS` như ngón tay thật. Chặn trang web lạ gửi lệnh (kiểm Host và Origin).
- Tự chọn tín hiệu và đặt tên: từ bảng I/O, rồi ghi chú trong chương trình (`; M20 = máy đang chạy`, timer lấy ghi chú đầu mạch, "D300 = số bước" ở đầu file). Không có bảng I/O: bit / thanh ghi chỉ đọc không ghi được coi là nút HMI / thông số.
- `mo_phong.py`: thêm móc `nghe`/`moc` để ghi diễn biến (không đổi kết quả mô phỏng).
- Quy trình: bước 6 thêm "cho khách nhìn thấy" (báo cáo + mời bấm thử), bàn giao kèm báo cáo. Màn bắt đầu: mục 6 mở báo cáo và bảng điều khiển của ví dụ. `bat_dau.py` tự thử tạo báo cáo.
- Đã thử: 2 ví dụ (6/6), chương trình cố ý sai (báo đúng kịch bản và dòng lỗi), 7 chương trình thật cũ không có bảng I/O đều tạo được báo cáo; bảng điều khiển đã chạy thử trên máy chiết rót (hiện đủ nút HMI và thông số).

## 0.2.0 — 19/12/2026 (đổi cách đóng gói: bộ thả vào thư mục)

- Trước: cài như plugin / skill vào Claude, AI tự quyết khi nào dùng, không có điểm bắt đầu. Sau: **tải ZIP → giải nén → mở thư mục bằng Claude Code → gõ "bắt đầu"**.
- Thêm `CLAUDE.md` ở gốc: Claude tự đọc khi mở thư mục, biết vai trò, biết chạy màn bắt đầu.
- Thêm skill `bat-dau` (gõ "bắt đầu" hoặc `/bat-dau`): tự kiểm máy, đưa danh sách 7 việc đánh số.
- Thêm `scripts/bat_dau.py`: kiểm Python và công cụ đọc PDF, tạo `du-an/` + `tai-lieu-plc/`, tự chạy thử soát lỗi + PLC ảo trên 2 ví dụ, liệt kê dự án đang dở và đang ở bước nào, liệt kê manual.
- Skill chuyển từ `plugins/lap-trinh-plc/skills/lap-trinh-plc/` sang `.claude/skills/lap-trinh-plc/`. Bỏ file plugin/marketplace.
- Bước 0 của quy trình: thư mục làm việc là thư mục của Bộ, không phải hỏi nữa.

## 0.1.0 — 18/12/2026 (bản đầu)

- Quy trình làm việc kiểu dịch vụ 10 bước, có cổng duyệt trước khi viết code (`SKILL.md`, `references/quy-trinh-chuyen-gia.md`).
- Hồ sơ PLC: Xinje XD/XL (mức A), Mitsubishi FX3U (mức A), FX3U Trung Quốc KW3U/KK3U (mức B).
- `kiem_tra.py`: soát lỗi cú pháp, toán hạng, địa chỉ, cấu trúc, cuộn kép, timer trùng, 16/32 bit, lệnh thiếu sườn, phát xung, bảng I/O, dừng khẩn; luật "bẫy" khi chép lệnh giữa hai hãng.
- `mo_phong.py`: PLC ảo theo vòng quét (timer, counter, sườn, STL, CJ/CALL, MC, trục xung Xinje/FX, vùng giữ khi mất điện) và ngôn ngữ kịch bản thử tiếng Việt có mô hình máy.
- `tai_lieu.py`: tải manual chỉ từ trang chính hãng, thêm manual của người dùng, chuyển chữ có số trang, tra cứu.
- `tao_hmi_touchwin.py`: tạo màn TouchWin Pro từ mô tả JSON (thử nghiệm).
- Ví dụ máy băng tải đẩy sản phẩm vào thùng, bản Xinje và bản FX3U, 6/6 kịch bản đạt.
- Đã thử công cụ trên chương trình thật của máy chiết rót: bắt được timer dùng trùng giữa hai POU (máy kẹt ở bước 1) và lỗi MUL/DIV 16 bit làm sai tần số.
