# FX3U TRUNG QUỐC (loại KW3U / KK3U) — hồ sơ `fx3u-trung-quoc-kw3u`, mức B

**Nói với khách ngay từ đầu:** "PLC FX3U Trung Quốc mỗi nhà làm một khác. Số liệu ở đây theo manual KW3U/KK3U; loại khác phải xem manual đi kèm máy."

- Lập trình bằng GX Works2 / GX Developer, chọn CPU **FX3U/FX3UC**. Tập lệnh và cú pháp theo FX3U (xem `mitsubishi-fx3u.md`).
- Manual KW3U là ảnh scan tiếng Trung (13 trang). Bản chữ do OCR: đọc được mã D/M, mất chữ Trung. **Con số quan trọng: xuất ảnh trang** (`xem-trang.ps1`) và xem tận mắt.
- **Phải hỏi khách số ngõ vào/ra thật** (đếm trên tem hoặc trên domino) và truyền `--vao N --ra M` cho `kiem_tra.py`.

## Khác FX3U chính hãng (KW3U tr.4–12)

| Mục | KW3U / KK3U | FX3U chính hãng |
|---|---|---|
| Vùng giữ khi mất điện | **Chỉ** D200–D1999, M500–M999, S500–S899, C100–C199, C220–C255 | D200–D7999, M500–M7679… |
| Phát xung | Y0, Y1 tới **200 kHz**; Y2, Y3 tới 50 kHz | Y0–Y2 tới 100 kHz |
| Tăng / giảm tốc | **Một** thanh ghi D8348 cho cả hai | D8348 tăng, D8349 giảm |
| Cờ xung | M8340 Y0 đang phát, M8349 dừng Y0, M8350 Y1 đang phát | giống |
| Đếm tốc độ cao | C235–C238 1 pha (X0–X3), C251 (X0–X1), C253 (X2–X3) 2 pha, tối đa **20 kHz**; M8198 ON → C251 nhân 4 | 100 kHz |
| Analog trên bo | Vào D6030–D6035 (0–4000 = 0–10 V, đổi được 0–20 mA, NTC); ra D7030, D7031 | không có |
| RS485 | 2 cổng; mặc định giao thức nạp, khung 19200, 7, E, 1; cài Modbus RTU bằng D8400/D8401 (cổng 2: D8420/D8421; D8401 bit0 = 1 → Modbus RTU, bit4 = 0 → master). **Gạt về STOP là cổng tự quay về giao thức nạp** | cần 485ADP-MB |

## Chưa chắc (phải thử trên máy)

- Cờ M8410: manual in nhầm, chưa rõ OFF/ON ứng với cổng nào.
- Lệnh Modbus cụ thể của KW3U: manual không ghi rõ. Viết xong phải thử thật từng lệnh.
- Mọi thứ khác không ghi ở trên: coi như giống FX3U, nhưng nhắc khách kiểm trên máy.
