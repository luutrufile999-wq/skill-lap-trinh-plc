# VÍ DỤ — MÁY BĂNG TẢI ĐẨY SẢN PHẨM VÀO THÙNG

> Ví dụ mẫu của skill: đi đủ quy trình (yêu cầu → I/O → trình tự → code → soát lỗi → mô phỏng).
> Hai bản: Xinje XD3-16T-E (`chuong-trinh-xinje.txt`) và Mitsubishi FX3U-32MT/ES (`chuong-trinh-fx3u.txt`).
> **Chưa chạy trên máy thật.**

## 1. Máy làm gì
Băng tải chở sản phẩm. Cảm biến X4 thấy sản phẩm (và xi lanh đang ở gốc) → dừng băng → xi lanh đẩy sản phẩm vào thùng → xi lanh rút về → đếm 1 → băng chạy tiếp. Đủ số sản phẩm/thùng thì máy dừng, đèn đỏ báo "đủ thùng"; thay thùng rồi bấm Start là bắt đầu thùng mới (bộ đếm tự xóa).

## 2. An toàn và lỗi
| Mã D70 | Lỗi | Phát hiện | Reset |
|---|---|---|---|
| 1 | Dừng khẩn | X2 = 0 (NC) | nhả nút + Stop/Reset |
| 2 | Kẹt xi lanh khi đẩy | lệnh đẩy mà chưa tới cuối X6 sau thời gian cài | Stop/Reset |
| 3 | Kẹt xi lanh khi rút | ở bước rút mà chưa về gốc X5 sau thời gian cài | Stop/Reset |
| 4 | Quá tải motor | X7 = 0 (rơ-le nhiệt NC) | hết quá tải + Stop/Reset |
| 5 | Chưa cài thông số | số/thùng hoặc thời gian = 0 | nhập thông số hoặc NẠP MẶC ĐỊNH |
| 6 | Đủ thùng | đếm đủ | thay thùng, bấm Start |

- Có lỗi: máy dừng, xi lanh rút về, đèn đỏ, còi kêu ngắt quãng 1 s.
- Nhả dừng khẩn: máy đứng yên, chờ Reset và Start.
- Mất điện: máy đứng yên khi có điện lại; thông số và số đếm còn nhớ.

## 3. Thông số (HMI)
| Xinje | FX3U | Tên | Mặc định |
|---|---|---|---|
| HD0 | D200 | Số sản phẩm / thùng | 12 |
| HD1 | D201 | Thời gian báo kẹt (0,1 s) | 30 (3,0 s) |
| HC0 (đọc HCD0) | C100 | Số đã đếm trong thùng | — |

## 4. Trình tự (D300 = số bước, M20 = máy chạy)
| Bước | Việc | Sang bước | Khi |
|---|---|---|---|
| 0 | băng chạy (Y0) | 1 | X4 có sản phẩm và X5 xi lanh ở gốc |
| 1 | đẩy (M101 → Y1) | 2 | X6 tới cuối |
| 2 | rút về | 0 (đếm +1) | X5 về gốc |
| — | máy dừng / lỗi | 0 | |

## 5. Kết quả tự kiểm
- `kiem_tra.py`: 0 lỗi, 0 cảnh báo (cả hai bản).
- `mo_phong.py`: 6/6 kịch bản đạt (cả hai bản): chạy bình thường + đủ thùng, dừng khẩn, kẹt xi lanh, mất điện, chưa cài thông số, quá tải.

Lệnh chạy lại (trong thư mục này):
```
python ../../scripts/kiem_tra.py chuong-trinh-xinje.txt --plc xinje-xd --model XD3-16T-E --io io-xinje.csv
python ../../scripts/mo_phong.py chuong-trinh-xinje.txt --plc xinje-xd --kb kich-ban-xinje.kb
python ../../scripts/kiem_tra.py chuong-trinh-fx3u.txt --plc mitsubishi-fx3u --model FX3U-32MT/ES --io io-fx3u.csv
python ../../scripts/mo_phong.py chuong-trinh-fx3u.txt --plc mitsubishi-fx3u --kb kich-ban-fx3u.kb
```
