# TÀI LIỆU MANUAL: lấy, chuyển chữ, tra cứu, ghi kiến thức

Skill **không kèm** file manual nào (bản quyền của hãng). Manual được lấy về **máy của khách** khi chạy skill.

## 1. Hai cách lấy manual

**Cách 1 — khách tự cung cấp.** Khách gửi file PDF (hoặc chỉ đường dẫn trên máy):
```
python <SKILL>/scripts/tai_lieu.py them "D:\Downloads\XDXL_Instruction_Manual.pdf" --ho-so xinje-xd
```

**Cách 2 — AI tự tìm và tải:**
1. Xem danh sách cần tải trong `references/nguon-manual.json` → `can_cho_tung_ho_so`. Chỉ tải những cái cần cho máy này (ví dụ không có servo thì không cần Positioning).
2. Tìm trên web bằng từ khóa trong `tu_khoa` (mã manual như `JY997D16601` rất chính xác). **Chỉ lấy link thuộc tên miền chính hãng** (`mien_chinh_hang`).
3. **Hỏi khách trước khi tải**: tên file, trang nguồn, dung lượng (nếu biết). Ví dụ:
   "Em sẽ tải *FX3 Programming Manual (JY997D16601)* từ mitsubishielectric.com, khoảng 20 MB, lưu vào `tai-lieu-plc/mitsubishi-fx3u/`. Anh đồng ý không?"
4. Khách đồng ý thì chạy:
   ```
   python <SKILL>/scripts/tai_lieu.py tai <link> --ho-so mitsubishi-fx3u
   ```
   Công cụ tự từ chối: tên miền lạ, trang chia sẻ lại (Scribd, ManualsLib…), link chuyển hướng ra ngoài, file không phải PDF (thường là trang đăng nhập), file > 300 MB.
5. **Tải không được** (bắt đăng nhập, link hỏng, bị từ chối): đưa khách link trang chính hãng, nhờ khách tự tải bằng trình duyệt rồi dùng Cách 1. Không tìm cách vượt đăng nhập, không lấy từ trang không chính hãng.
6. Tên miền không có trong danh sách nhưng khách khẳng định là trang chính hãng: hỏi khách xác nhận rồi mới thêm `--cho-phep-mien <ten-mien>`.

FX3U Trung Quốc: manual là tờ giấy/PDF nhà bán gửi kèm. Xin khách ảnh chụp hoặc file. Ảnh chụp: đọc trực tiếp bằng mắt (Read ảnh), ghi các con số vào sổ kiến thức kèm "ảnh khách gửi, ngày …".

## 2. Chuyển sang chữ

```
python <SKILL>/scripts/tai_lieu.py chuyen-chu
```
Cần `pdftotext` (Poppler) hoặc `pypdf`. Mỗi trang mở đầu bằng `==== TRANG N ====` (N = thứ tự trang trong PDF).
PDF ảnh scan → công cụ nhắc dùng OCR của Windows (`ocr-pdf.ps1`, chỉ đọc chữ Latin và số, không đọc chữ Trung).

## 3. Tra cứu: làm đúng thứ tự (đỡ tốn công, đỡ sai)

1. **`tai-lieu-plc/KIEN-THUC-DA-KIEM.md`** (sổ kiến thức của khách, bản đầu chép từ skill). Có thì dùng luôn.
2. **Hồ sơ PLC** (`profiles/*.json`): vùng nhớ, toán hạng, cờ.
3. **Tra bản chữ**, KHÔNG đọc cả file:
   ```
   python <SKILL>/scripts/tai_lieu.py tra D8348                       # mọi manual
   python <SKILL>/scripts/tai_lieu.py tra "receive timeout" -f Instruction -c 2
   python <SKILL>/scripts/tai_lieu.py tra "D834[0-9]" -r -w
   python <SKILL>/scripts/tai_lieu.py trang Positioning 87 88         # đọc đúng trang
   ```
   Tên thanh ghi, mã lỗi: dùng `-w` (khớp nguyên từ). Tìm theo nghĩa: thử vài từ khóa tiếng Anh.
4. **Xem ảnh trang** khi cần hình, sơ đồ, bảng lệch cột, trang scan:
   ```
   powershell -NoProfile -ExecutionPolicy Bypass -File <SKILL>/scripts/xem-trang.ps1 -Pdf <file.pdf> -From 8 -To 10 -OutDir <thư mục tạm>
   ```
   Bảng nhiều cột bị lệch: `pdftotext -f N -l N -raw -enc UTF-8 <file.pdf> -`.

## 4. Ghi kiến thức mới

Kiểm chứng xong một con số **khi đang làm dự án** → thêm ngay một dòng vào `tai-lieu-plc/KIEN-THUC-DA-KIEM.md`: nội dung, manual, trang. Lần sau khỏi tra lại.
Không kiểm được → ghi vào mục "Chưa kiểm chứng" và nói rõ với khách. Không đưa số chưa kiểm vào chương trình như sự thật.
Khách chỉ hỏi kiến thức (không phải đang làm dự án): trả lời, không cần ghi file.
