# BÀN GIAO — Máy băng tải đẩy sản phẩm vào thùng · phiên bản v1 · ngày 21/12/2026

> Ví dụ mẫu. Bản đặc tả: `DAC-TA.md` phiên bản 1, đã duyệt 21/12/2026.

## 1. File giao
| File | Nội dung | Có |
|---|---|---|
| `DAC-TA.md` (+ trang `DAC-TA.html` tạo bằng `dac_ta.py html`) | Bản đặc tả máy đã duyệt, có lưu đồ | có |
| `chuong-trinh-xinje.txt` / `chuong-trinh-fx3u.txt` | Chương trình gốc, ghi chú tiếng Việt | có |
| bản dán `chuong-trinh-xdppro.txt` | tạo bằng `xuat_phan_mem.py ban-dan` | tạo khi cần |
| `DAU-DAY.md`, `VAT-TU.md` | Hướng dẫn đấu dây, sơ đồ (trang `.html`), vật tư — bản Xinje | có |
| `HUONG-DAN-VAN-HANH.md` | Hướng dẫn cho công nhân | có |
| `io-xinje.csv`, `io-fx3u.csv` | Bảng vào/ra | có |

## 1b. Đưa vào phần mềm và nạp PLC (khách tự làm)
- XDPPro: theo `references/dua-code-vao-phan-mem.md` mục 2B (dán ở View → Show Instruction List/Ladder, Grammar Check, lưu), rồi mục 3 thêm chú thích địa chỉ.
- Nạp xuống PLC: mục 4 của cùng tài liệu (USB, Xnet, Download User Program → Stop and download → Run).
- GX Works2 (bản FX3U): cách dán CHƯA KIỂM trên máy thật (mục 5).

## 2. Kết quả tự kiểm
- Bản đặc tả: `dac_ta.py kiem` → SẴN SÀNG VIẾT CODE, 6 tiêu chí nghiệm thu đều có kịch bản.
- Soát lỗi: 0 lỗi, 0 cảnh báo (cả hai bản).
- Mô phỏng: 6/6 kịch bản đạt (cả hai bản): NT1 chạy bình thường + đủ thùng, NT2 dừng khẩn, NT3 kẹt xi lanh, NT4 mất điện, NT5 chưa cài thông số, NT6 quá tải.
- Phần mô phỏng gần đúng / chưa kiểm: không dùng lệnh mô phỏng gần đúng. **Chưa chạy trên máy thật.**

## 3. Lưu ý đấu dây
- Xem `DAU-DAY.md`: ngõ vào NPN (COM ngõ vào → 0V), ngõ ra transistor (tải +24V → tải → Y, COM → 0V).
- Motor băng tải qua rơ-le trung gian và contactor; van có diode.
- Dừng khẩn: nút 2 tiếp điểm NC, một tiếp điểm cắt nguồn van và cuộn contactor.

## 4. Checklist chạy thử (làm theo thứ tự, có người đứng ở nút dừng khẩn)
1. [ ] Chưa cấp nguồn: kiểm dây theo `DAU-DAY.md`, đo không chạm chập 24V/0V.
2. [ ] Cấp nguồn PLC, **chưa** cấp nguồn động lực và khí. Nạp chương trình, PLC ở STOP.
3. [ ] Tác động từng nút / cảm biến: đèn LED ngõ vào đúng địa chỉ (X0, X1, X4, X5, X6).
4. [ ] Dừng khẩn và rơ-le nhiệt: bình thường đèn X2, X7 sáng; nhấn dừng khẩn → X2 tắt.
5. [ ] Ép từng ngõ ra bằng Free Monitor: Y0 rơ-le motor, Y1 van, Y2–Y4 đèn, còi.
6. [ ] Cấp khí và động lực. RUN. Nhập số sản phẩm 3, thời gian báo kẹt 30.
7. [ ] Chạy không tải một thùng 3 sản phẩm; thử Stop, dừng khẩn giữa chừng, nhả ra (không tự chạy).
8. [ ] Giữ xi lanh không cho tới cuối → sau 3 s báo mã 2, còi kêu; thả ra, Reset được.
9. [ ] Tắt nguồn giữa chu trình, bật lại → máy đứng yên, thông số và số đếm còn.
10. [ ] Chạy có tải, theo dõi năng suất.

Ghi lại hiện tượng lạ (đèn LED nào, mã lỗi D70, giá trị D300, lúc nào) để gửi lại sửa.
