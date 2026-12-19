# Nhật ký thay đổi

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
