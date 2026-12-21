# ĐƯA CODE VÀO PHẦN MỀM LẬP TRÌNH VÀ CHO PHẦN MỀM KIỂM LẠI

Đọc khi khách chọn dịch vụ "đưa code vào phần mềm" (bước 7 của quy trình).

**Ranh giới:** AI chỉ đưa code vào phần mềm, cho phần mềm kiểm cú pháp, lưu file project vào thư mục dự án.
**AI KHÔNG BAO GIỜ bấm nạp xuống PLC** (Download / Write to PLC), không bấm RUN/STOP PLC, không đổi cài đặt cổng truyền thông. Việc nạp do khách làm, theo mục 4.

---

## 1. Chuẩn bị file (luôn làm, không cần điều khiển máy tính)

```
python <SKILL>/scripts/xuat_phan_mem.py ban-dan   du-an/<may> --plc <id>   # chuong-trinh-xdppro.txt / -gxworks2.txt
python <SKILL>/scripts/xuat_phan_mem.py chu-thich du-an/<may> --plc <id>   # chu-thich-dia-chi.csv (có dấu)
```
- Bản dán: chú thích dòng **không dấu**, chỉ đặt trước lệnh đầu mạch và trước GROUP (thành tên nhóm). XDPPro lưu chú thích dòng bằng bảng mã ANSI nên chữ có dấu bị hỏng.
- Chú thích địa chỉ có dấu (tên X, Y, M, D…) đưa vào file `.xdp` sau, ở mục 3.

## 2. Hai cách đưa vào XDPPro

Hỏi khách: **(A) em tự làm trên máy anh/chị** (cần quyền điều khiển máy tính), hay **(B) anh/chị tự làm theo hướng dẫn từng bước**.
Không có công cụ điều khiển máy tính (computer use) trong phiên này → chỉ có cách B, nói rõ với khách.

### A. AI tự làm (computer use, Windows)

Đã làm thành công trên máy thật với XDPPro 3.8.0 (máy thu giấy): dán danh sách lệnh, chuyển ladder, Grammar Check, lưu `.xdp`. Tên menu có thể khác nhẹ theo phiên bản: **đọc màn hình trước khi bấm**.

1. **Kiểm XDPPro có đang mở không.** Đang mở → hỏi khách có project chưa lưu không. **Không đóng, không sửa project khách đang mở.**
2. Xin quyền điều khiển ứng dụng XDPPro. Tên trong menu Start thường là **"Xinje PLC Program Tool"**.
3. Mở XDPPro **bằng công cụ điều khiển máy tính** (open_application). Mở bằng lệnh dòng lệnh có thể chạy mà không có cửa sổ nào hiện ra.
   Cửa sổ có thể mở ở **màn hình thứ hai**: dùng danh sách cửa sổ để tìm.
4. **Gặp hộp "Abend Recovery"** (hỏi khôi phục project đóng bất thường): đó là dữ liệu của KHÁCH. **DỪNG, không bấm Recovery hay Cancel**, hỏi khách. Khách chưa trả lời thì tắt bản XDPPro mình vừa mở; dữ liệu khôi phục vẫn còn trong `XDPPro\…\Backup`.
5. Tạo project mới (File → New), **chọn đúng model** theo DAC-TA mục 1 (ví dụ XD3-16). Lưu ngay vào `du-an/<may>/<ten-may>.xdp`.
6. **View → Show Instruction List/Ladder** (chuyển sang dạng danh sách lệnh). Chọn hết, dán nội dung `chuong-trinh-xdppro.txt`.
7. Chuyển lại dạng ladder (cùng lệnh View). XDPPro dịch sang ladder: báo lỗi thì đọc thông báo, sửa ở `chuong-trinh.txt`, chạy lại kiem_tra + mo_phong, làm lại bản dán.
8. Chạy **Grammar Check** (kiểm cú pháp của XDPPro). Ghi số bước, số lỗi vào `NHAT-KY.md`.
9. Lưu (File → Save). Chụp màn hình ladder một vùng để gửi khách.
10. Tắt XDPPro (chỉ cửa sổ mình mở).

### B. Khách tự làm (đưa hướng dẫn này, thay tên file)

1. Mở XDPPro → **File → New** → chọn model PLC (ví dụ **XD3-16**) → lưu vào thư mục dự án.
2. Mở `chuong-trinh-xdppro.txt` bằng Notepad → **Ctrl+A**, **Ctrl+C**.
3. Trong XDPPro: **View → Show Instruction List/Ladder** để sang dạng danh sách lệnh → bấm vào vùng lệnh → **Ctrl+A**, **Ctrl+V**.
4. **View → Show Instruction List/Ladder** lần nữa để về dạng ladder. Không báo lỗi là được.
5. Chạy **Grammar Check**. Báo lỗi thì chụp màn hình gửi lại.
6. **File → Save**.

## 3. Thêm chú thích địa chỉ tiếng Việt vào file .xdp

Sau khi đã có file `.xdp` (đã lưu, XDPPro đã đóng file đó):
```
python <SKILL>/scripts/xuat_phan_mem.py them-chu-thich du-an/<may>/<ten>.xdp --plc xinje-xd
```
- Tạo **bản sao** `<ten>-chu-thich.xdp`, không sửa file gốc, không ghi đè.
- Mở bản sao bằng XDPPro, kiểm: số bước không đổi, Grammar Check không lỗi, chú thích hiện đúng chữ có dấu. Đúng thì giao bản sao cho khách.

## 4. Nạp xuống PLC — KHÁCH tự làm (đưa hướng dẫn, ghi vào BAN-GIAO.md)

XDPPro, cáp USB (PLC XD3 có cổng USB từ phần cứng 3.2):
1. Cấp nguồn PLC, cắm cáp USB.
2. Mở file `.xdp`. **Options → Software Serial Port Settings → New**: Interface **USB**, Protocol **Xnet** → **Restart service** → OK. Góc dưới phải hiện kết nối và chu kỳ quét.
3. **PLC Operation → Download User Program** → **Stop and download**, nạp kèm cấu hình.
4. Nạp xong bấm **Run**. Đèn RUN sáng.
5. Chạy thử theo checklist trong `BAN-GIAO.md`, có người đứng ở nút dừng khẩn.

## 5. GX Works2 / GX Developer (FX3U) — CHƯA KIỂM trên máy thật

- `xuat_phan_mem.py ban-dan … --plc mitsubishi-fx3u` tạo `chuong-trinh-gxworks2.txt`.
- Hướng dẫn chung (CHƯA KIỂM, nói rõ với khách): tạo project FX3U/FX3UC, mở chương trình ở chế độ **List** (danh sách lệnh), nhập / dán lệnh, **Convert (F4)**, kiểm lỗi, lưu.
- Không chắc dán được nhiều dòng một lúc: nếu không dán được, khách gõ theo danh sách hoặc dùng ladder.
- Khi đã thử thành công trên máy thật: ghi lại các bước đúng vào file này và vào CHANGELOG của bộ.
