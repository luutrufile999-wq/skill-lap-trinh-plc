# CÔNG CỤ CỦA SKILL (Python 3.8+, chỉ thư viện chuẩn)

`<SKILL>` = thư mục chứa `SKILL.md`. Chạy lệnh từ thư mục dự án của khách.

| Công cụ | Việc |
|---|---|
| `scripts/kiem_tra.py` | Soát lỗi chương trình: cú pháp, toán hạng, địa chỉ, cấu trúc, cuộn kép, 16/32 bit, sườn, I/O, an toàn |
| `scripts/mo_phong.py` | PLC ảo chạy theo vòng quét + chạy kịch bản thử |
| `scripts/tai_lieu.py` | Môi trường, tải/thêm manual, chuyển chữ, tra cứu |
| `scripts/tao_hmi_touchwin.py` | Tạo màn TouchWin Pro (.xjp) từ mô tả JSON (thử nghiệm) |
| `scripts/ocr-pdf.ps1`, `scripts/xem-trang.ps1` | (Windows) đọc chữ PDF scan, xuất ảnh trang |
| `profiles/*.json` | Hồ sơ PLC: vùng nhớ, model, lệnh, bẫy, cách nạp |

## 1. Bảng I/O (`io.csv`)

UTF-8, dòng đầu là tên cột:
```
dia_chi,ten,loai,vai_tro,ghi_chu
X0,Nút Start,vao,,NO
X2,Dừng khẩn,vao,dung_khan|nc,nút nấm NC, đi dây cứng cắt nguồn van
X7,Rơ-le nhiệt motor,vao,an_toan|nc,
Y0,Motor băng tải,ra,,contactor K1
Y2,Đèn xanh,ra,khong_an_toan,đèn báo không cần qua an toàn
M30,Nút CHẠY trên HMI,hmi,,
HD0,Thời gian đẩy (0,1 s),tham_so,,HMI nhập 1–999
D70,Mã lỗi cho HMI,noi_bo,,
```
- `loai`: `vao` | `ra` | `hmi` (HMI ghi/đọc) | `tham_so` (HMI nhập, phải giữ khi mất điện) | `noi_bo`.
- `vai_tro` (cách nhau `|`): `dung_khan`, `nc` (thường đóng), `an_toan`, `khong_an_toan` (ngõ ra được phép không phụ thuộc an toàn), `bao_loi`.
- Có dấu phẩy trong ô thì bọc ô bằng dấu nháy kép.

## 2. Soát lỗi

```
python <SKILL>/scripts/kiem_tra.py --ds
python <SKILL>/scripts/kiem_tra.py chuong-trinh.txt --plc xinje-xd --model XD3-16T-E --io io.csv
python <SKILL>/scripts/kiem_tra.py chuong-trinh.txt --plc mitsubishi-fx3u --model FX3U-32MT/ES --io io.csv
python <SKILL>/scripts/kiem_tra.py chuong-trinh.txt --plc fx3u-trung-quoc-kw3u --vao 24 --ra 16 --io io.csv
```
Mã thoát 0 = không có LỖI. `--json` để đọc bằng máy.
Chương trình: mỗi dòng một lệnh, ghi chú sau `;`. Bản xuất GX Works2 dạng `M2(ten_bien)` đọc được; nhiều program file nối tiếp (mỗi file kết thúc `END`) đọc được.
Bỏ qua cảnh báo đã cân nhắc: cuối dòng thêm `; @bo-qua:MA lý do` (MA là mã in ra, ví dụ `CAN_SUON`).

| Mã | Ý nghĩa |
|---|---|
| BAY | cú pháp của hãng khác / bẫy đã biết |
| LENH_LA, SO_TOAN_HANG, LOAI_TOAN_HANG | lệnh không có, sai số / loại toán hạng |
| NGOAI_VUNG, BAT_PHAN, NGOAI_MODEL | địa chỉ ngoài vùng nhớ, X8/X9, chân không có trên model |
| CAU_TRUC | thiếu LD, ANB/ORB thừa thiếu, GROUP/STL/MC/FOR không đóng, CALL thiếu nhãn, chương trình con trước FEND, thiếu SRET |
| CUON_KEP, TIMER_TRUNG, TRON_OUT_SET | ghi một bit/timer ở nhiều chỗ |
| CHONG_32BIT, DMUL_16BIT, DOC_16_SO_32, DOC_32_SO_16 | lẫn 16/32 bit |
| CAN_SUON | lệnh chạy mỗi vòng quét (INC, ALT, FWRT…) thiếu sườn |
| DOC_KHONG_GHI, GHI_KHONG_DOC, TIMER_KHONG_CHAY | biến chỉ đọc / chỉ ghi |
| CHAN_XUNG, XUNG_RO_LE, XUNG_KHONG_KHOA | phát xung sai chân, model rơ-le, thiếu khóa trục bận |
| IO, IO_THUA, IO_THIEU, THAM_SO_KHONG_GIU | đối chiếu bảng I/O |
| DUNG_KHAN | không có dừng khẩn / không dùng NC / ngõ ra không phụ thuộc an toàn |

## 3. Mô phỏng và kịch bản

```
python <SKILL>/scripts/mo_phong.py chuong-trinh.txt --plc xinje-xd --kb kich-ban.kb
python <SKILL>/scripts/mo_phong.py chuong-trinh.txt --plc xinje-xd --kb kich-ban.kb --vet "Y0 Y1 M20 D300 HSD0:d"
python <SKILL>/scripts/mo_phong.py chuong-trinh.txt --plc mitsubishi-fx3u --chay 3s --dat "X2=1 X7=1"
```
Cú pháp kịch bản: xem phần đầu `mo_phong.py` và mẫu `templates/ho-so-du-an/kich-ban.kb`.

Điều PLC ảo làm giống PLC thật: quét từ trên xuống, ngõ vào đọc đầu vòng quét, cuộn kép thì chỗ sau thắng, sườn nhớ theo từng lệnh, timer theo đơn vị của từng hãng, counter theo sườn, vùng giữ khi `MAT_DIEN`, nhiều END nối tiếp, CJ/CALL/FOR/STL/MC, trục xung (Xinje theo sườn, FX phải giữ điều kiện, cờ bận, vị trí 32 bit).
Gần đúng / không có: ZRN (coi về gốc sau 0,5 s với Xinje), Modbus (luôn thành công, không có dữ liệu thật), PID, đếm tốc độ cao (đặt HSCD bằng `DAT`), lệnh ghi "KHÔNG hỗ trợ" trong báo cáo. Báo cáo luôn liệt kê các lệnh này: nói lại với khách.

Viết kịch bản tốt:
- Mô hình máy (`MO_HINH`) cho mọi cảm biến phản hồi của cơ cấu (xi lanh ra → cảm biến cuối…), để chu trình chạy tự nhiên.
- Giả lập hỏng: `TAT_MO_HINH` rồi chờ quá thời gian báo lỗi.
- Kiểm sau **một vòng quét** (`CHO 50ms`) khi điều kiện vừa đổi: PLC thật cũng cần một vòng quét để các vùng phía trên thấy kết quả của vùng phía dưới.
- Dùng `CHO_DEN … TOI_DA` thay vì `CHO` + `KIEM` khi không biết chính xác thời điểm.
