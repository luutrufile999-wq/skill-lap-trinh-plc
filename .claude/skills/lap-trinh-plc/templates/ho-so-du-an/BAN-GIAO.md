# BÀN GIAO — <tên máy> · phiên bản <v…> · ngày <…>

## 1. File giao
- `chuong-trinh.txt` — chương trình dạng danh sách lệnh (<cách đưa vào phần mềm, theo hồ sơ PLC>)
- `ghi-chu-dia-chi.csv` — ghi chú địa chỉ để nhập vào phần mềm (Export một lần để khớp cột)
- `io.csv` — bảng đấu dây vào/ra
- (nếu khách chọn xem mô phỏng trực quan) `chuong-trinh-bao-cao.html` — báo cáo trực quan: kết quả soát lỗi, biểu đồ thời gian từng kịch bản (mở bằng trình duyệt, không cần mạng)
- (nếu khách chọn) Bảng điều khiển ảo để tự bấm thử: mở bộ bằng Claude Code, gõ "mở bảng điều khiển <tên máy>" (hoặc `python .claude/skills/lap-trinh-plc/scripts/bang_dieu_khien.py du-an/<tên máy>/chuong-trinh.txt --plc <hồ sơ> --io du-an/<tên máy>/io.csv --kb du-an/<tên máy>/kich-ban.kb`)
- <HMI: file .xjp — mở bản sao, Compile, Simulation trước khi nạp>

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
