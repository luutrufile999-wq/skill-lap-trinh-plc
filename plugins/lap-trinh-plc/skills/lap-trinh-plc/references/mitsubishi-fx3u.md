# MITSUBISHI FX3U — GX Works2 (hồ sơ `mitsubishi-fx3u`, mức A)

Nguồn: FX3 Programming Manual JY997D16601 (FX-PRG), FX3U Hardware JY997D16501 (FX-HW), FX3 Positioning JY997D16801 (FX-POS), FX Data Communication JY997D16901 (FX-DATA), FX3 Analog JY997D16701 (FX-AN). Viết cho **Simple Project** (lập trình bằng địa chỉ).

## 1. Vùng nhớ (FX-PRG tr.88–91)

| Loại | Vùng | Giữ khi mất điện (mặc định) |
|---|---|---|
| Ngõ vào / ra | X000–X367, Y000–Y367 (bát phân), tổng vào+ra ≤ 256 | — |
| Relay phụ | M0–M499 thường; **M500–M1023 giữ (đổi được)**; M1024–M7679 giữ cố định; M8000–M8511 đặc biệt | M500 trở lên |
| Bước | S0–S499 thường; S500–S899 giữ; S900–S999 báo động; S1000–S4095 giữ | |
| Timer | xem bảng mục 2 | T246–T255 cộng dồn |
| Counter | C0–C99 thường; **C100–C199 giữ**; C200–C219 / C220–C234 32 bit 2 chiều (chiều đếm M8200+); C235–C255 tốc độ cao | |
| Thanh ghi | D0–D199 thường; **D200–D511 giữ (đổi được)**; D512–D7999 giữ cố định; D8000–D8511 đặc biệt | D200 trở lên |
| Mở rộng | R0–R32767 (giữ) | |
| Chỉ số | V0–V7, Z0–Z7 (`D0Z0`) | |
| Ghép bit | K1X0…K8X0, K4M0, K4Y0 | |

Model: -16M = 8/8, -32M = 16/16, -48M = 24/24, -64M = 32/32, -80M = 40/40, -128M = 64/64 (FX-HW tr.50). MR = rơ-le, MT/ES = transistor sink, MT/ESS = transistor source.
Ngõ vào: chân **S/S** nối 24V = sink (cảm biến NPN); nối 0V = source (cảm biến PNP) (FX-HW tr.180).

## 2. Timer — đơn vị nằm ở số timer (FX-PRG tr.88, tr.90)

| Số timer | Đơn vị | Loại |
|---|---|---|
| T0–T191 | 100 ms | thường |
| T192–T199 | 100 ms | dùng trong chương trình con / ngắt |
| T200–T245 | **10 ms** | thường |
| T246–T249 | 1 ms | cộng dồn (giữ) |
| T250–T255 | 100 ms | cộng dồn (giữ) |
| T256–T511 | 1 ms | thường |

`OUT T0 K50` = 5 s; `OUT T200 K50` = 0,5 s. Giá trị đang đếm đọc thẳng `T0` như thanh ghi.

## 3. Cờ / thanh ghi đặc biệt hay dùng

| Địa chỉ | Nghĩa |
|---|---|
| M8000 / M8001 | luôn ON / luôn OFF |
| M8002 / M8003 | ON / OFF vòng quét đầu |
| M8011 / M8012 / M8013 / M8014 | xung 10 ms / 100 ms / 1 s / 1 phút |
| M8029 | lệnh (xung…) chạy xong |
| M8340 / M8350 | Y000 / Y001 đang phát xung (FX-POS tr.91) |
| M8349 | ON = dừng xung Y000 |
| D8340–D8341 | vị trí hiện tại Y000 (32 bit); Y001: D8350–D8351 |
| D8342 | tốc độ nền; D8343–D8344 tốc độ tối đa (mặc định 100.000 Hz) |
| D8348 / D8349 | thời gian **tăng** / **giảm** tốc Y000 (mặc định 100 ms, 50–5000) (FX-POS tr.93) |
| D8013…D8019 | giây … thứ (đồng hồ) |

## 4. Cú pháp đặc trưng FX

| Việc | FX3U |
|---|---|
| Timer / counter | `OUT T0 K50`, `OUT C0 K10`, 32 bit: `OUT C200 K100000` |
| So sánh 32 bit | `LDD=`, `ANDD>`, `ORD<` (**chữ D sau**) |
| Ngăn xếp | `MPS` / `MRD` / `MPP` có (tối đa 11 tầng) |
| Khối chung | `MC N0 M100` … `MCR N0` (lồng N0–N7) |
| Bước | `STL S0` … `RET` (một RET cuối khối STL) |
| Lệnh 32 bit | thêm D đầu: `DMOV`, `DADD`… |
| Chạy 1 lần | thêm P cuối: `MOVP`, `INCP`, `DMOVP` |
| Số thực | `FLT`, `DEADD`, `DEMUL`, `DEDIV`, `INT` |
| Bit trong word | `D0.0` (FX-PRG tr.163) |

## 5. Phát xung (FX-POS)

Y000–Y002, tới 100 kHz (MT). Tải chân xung 10–100 mA.
- `DPLSV tần_số Y0 Y4`: chạy theo tốc độ khi còn điều kiện (JOG), tần số âm = ngược.
- `DDRVA vị_trí tần_số Y0 Y4` / `DDRVI`: **phải GIỮ điều kiện ON** tới khi xong (M8029 ON). Tắt điều kiện giữa chừng là dừng.
- `DZRN tốc_độ tốc_độ_chậm cảm_biến_gốc Y0`: về gốc.
- Mẫu tự giữ quen thuộc: `LD M7 / OR M8340 / ANB / DDRVA …` để lệnh không bị tắt khi nhả nút.

## 6. Truyền thông

- Modbus RTU **chỉ** với FX3U-485ADP-MB hoặc 232ADP-MB (card 485-BD không chạy Modbus), FX3U đời 2.40 trở lên. Mã lỗi Modbus D8402 (kênh 1) / D8422 (kênh 2) (FX-DATA tr.40, tr.52, tr.167).
- Lệnh `ADPRW`: tra manual MODBUS của FX3 trước khi viết (chưa có trong sổ kiến thức).
- Đếm tốc độ cao: 1 pha tới 100 kHz, 2 pha tới 50 kHz (FX-HW tr.219).
- Analog FX3U-4AD: 4–20 mA → 0–16000; ±10 V → ±32000 (FX-AN tr.98, tr.107). PID: vùng tham số chiếm 25 ô (FX-PRG tr.478).

## 7. Thao tác GX Works2

| Việc | Cách làm |
|---|---|
| Nhập chương trình dạng chữ | Chế độ List (danh sách lệnh), gõ từng dòng; đổi qua lại ladder ở menu View. **Dán nhiều dòng một lúc chưa được kiểm chứng**: thử vài dòng trước, không được thì gõ tay hoặc vẽ ladder theo bản IL |
| Ghi chú địa chỉ | *Device Comment*: nhập/xuất CSV (Export một lần để biết đúng cột) |
| Nạp | *Online → Write to PLC* |
| Xem giá trị | *Watch* window |
| Vùng giữ | *Parameter → PLC Parameter → Device* (đổi phạm vi latch) |
| Phát xung | *Parameter → Positioning* |

## 8. Bẫy hay gặp

Hai OUT cùng một timer ở hai program file/POU (chỗ OFF xóa timer → máy kẹt); `MUL` 16 bit cho ra 32 bit nhưng `DIV` sau đó đọc 16 bit; dùng T200–T245 tưởng là 100 ms; thả điều kiện DDRVA làm trục dừng; dùng card 485-BD để chạy Modbus.
