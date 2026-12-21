# BÀN GIAO — <tên máy> · phiên bản <v…> · ngày <…>

## 1. File giao
| File | Nội dung | Có |
|---|---|---|
| `DAC-TA.html` | Bản đặc tả máy đã duyệt, có lưu đồ (phiên bản <…>) | có |
| `chuong-trinh.txt` | Chương trình gốc, có ghi chú tiếng Việt | có |
| `chuong-trinh-xdppro.txt` / `-gxworks2.txt` | Bản dán vào phần mềm (chú thích không dấu) | có |
| `<ten>.xdp` / `<ten>-chu-thich.xdp` | Project XDPPro đã kiểm cú pháp, bản có chú thích địa chỉ | <nếu đã làm bước 7.2> |
| `DAU-DAY.html`, `VAT-TU.md` | Sơ đồ, hướng dẫn đấu dây, danh sách vật tư | <nếu khách chọn 7.1> |
| `HUONG-DAN-VAN-HANH.html` | Hướng dẫn cho công nhân, in dán cạnh máy | <nếu khách chọn 7.5> |
| `<…>.xjp` | Màn HMI (mở bản sao, Compile, Simulation trước khi nạp) | <nếu có HMI> |
| `chuong-trinh-bao-cao.html` | Báo cáo mô phỏng có biểu đồ thời gian | <nếu khách chọn 7.4> |
| `io.csv`, `chu-thich-dia-chi.csv` | Bảng vào/ra, chú thích địa chỉ (mở bằng Excel) | có |

## 1b. Đưa vào phần mềm và nạp PLC (khách tự làm)
- Đưa code vào XDPPro / GX Works2: <AI đã làm, file .xdp ở trên / theo hướng dẫn mục 2B của references/dua-code-vao-phan-mem.md — chép các bước vào đây>.
- Nạp xuống PLC: <chép các bước mục 4 của references/dua-code-vao-phan-mem.md, thay tên file>.

## 2. Kết quả tự kiểm
- Soát lỗi: 0 lỗi, <n> cảnh báo đã xử lý (xem NHAT-KY.md)
- Mô phỏng: <n>/<n> kịch bản đạt: <liệt kê>
- Phần mô phỏng gần đúng / chưa kiểm: <Modbus, ZRN, …> → **phải thử trên máy**

## 3. Lưu ý đấu dây
- Kiểu ngõ vào: <NPN/PNP, S/S …>
- Nguồn cảm biến: <…>
- Tải cảm: diode/RC cho <…>
- Dừng khẩn: đi dây cứng cắt <…>

## 4. Checklist chạy thử (làm theo thứ tự, có người đứng ở nút dừng khẩn)
1. [ ] Chưa cấp nguồn: kiểm dây theo `io.csv`, đo không chạm chập 24V/0V.
2. [ ] Cấp nguồn PLC, **chưa** cấp nguồn động lực. Nạp chương trình, PLC ở STOP.
3. [ ] Tác động từng nút / cảm biến: đèn LED ngõ vào đúng địa chỉ.
4. [ ] Dừng khẩn: nhấn → đèn LED ngõ vào tắt (NC).
5. [ ] RUN, chế độ tay: chạy từng ngõ ra, đúng cơ cấu, đúng chiều.
6. [ ] Cấp nguồn động lực. Chạy tay từng cơ cấu, kiểm giới hạn hành trình, khóa chéo.
7. [ ] Chạy tự động **không tải** một chu trình; thử Stop, dừng khẩn giữa chừng, nhả ra (không tự chạy).
8. [ ] Thử từng lỗi (che cảm biến, giữ xi lanh) → báo đúng, reset được.
9. [ ] Tắt nguồn giữa chu trình, bật lại → máy đứng yên, thông số còn.
10. [ ] Chạy có tải, theo dõi năng suất.

Ghi lại hiện tượng lạ (đèn LED nào, giá trị thanh ghi nào, lúc nào) để gửi lại sửa.
