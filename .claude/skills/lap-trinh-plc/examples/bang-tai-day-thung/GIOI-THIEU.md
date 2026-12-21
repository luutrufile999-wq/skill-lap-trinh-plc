# VÍ DỤ MẪU — MÁY BĂNG TẢI ĐẨY SẢN PHẨM VÀO THÙNG

> Ví dụ đủ hồ sơ của Bộ lập trình PLC: đặc tả → I/O → code → tự kiểm → phần cứng → vận hành → bàn giao.
> Hai bản chương trình: Xinje XD3-16T-E và Mitsubishi FX3U-32MT/ES, cùng một bản đặc tả.
> **Chưa chạy trên máy thật.**

| File | Nội dung |
|---|---|
| `DAC-TA.md` | Bản đặc tả máy (đã duyệt), có bảng bước để vẽ lưu đồ |
| `io-xinje.csv`, `io-fx3u.csv` | Bảng vào/ra hai bản |
| `chuong-trinh-xinje.txt`, `chuong-trinh-fx3u.txt` | Chương trình |
| `kich-ban-xinje.kb`, `kich-ban-fx3u.kb` | 6 kịch bản thử, đặt tên theo tiêu chí nghiệm thu NT1–NT6 |
| `DAU-DAY.md`, `VAT-TU.md` | Hướng dẫn đấu dây, vật tư (bản Xinje) |
| `HUONG-DAN-VAN-HANH.md` | Hướng dẫn cho công nhân |
| `BAN-GIAO.md` | Biên bản bàn giao |

Kết quả tự kiểm: `kiem_tra.py` 0 lỗi, 0 cảnh báo; `mo_phong.py` 6/6 kịch bản đạt (cả hai bản).

Lệnh chạy lại (trong thư mục này). Trang .html tạo ra thì lưu ra ngoài thư mục bộ (ví dụ `du-an/_vi-du/`):
```
python ../../scripts/dac_ta.py kiem . --io io-xinje.csv --kb kich-ban-xinje.kb
python ../../scripts/kiem_tra.py chuong-trinh-xinje.txt --plc xinje-xd --model XD3-16T-E --io io-xinje.csv
python ../../scripts/mo_phong.py chuong-trinh-xinje.txt --plc xinje-xd --kb kich-ban-xinje.kb
python ../../scripts/kiem_tra.py chuong-trinh-fx3u.txt --plc mitsubishi-fx3u --model FX3U-32MT/ES --io io-fx3u.csv
python ../../scripts/mo_phong.py chuong-trinh-fx3u.txt --plc mitsubishi-fx3u --kb kich-ban-fx3u.kb
```
