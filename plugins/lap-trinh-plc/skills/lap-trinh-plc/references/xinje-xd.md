# XINJE XD / XL — phần mềm XDPPro (hồ sơ `xinje-xd`, mức A)

Nguồn: XDXL Instruction Manual, XDXL Hardware Manual PD01 v1.6, XDXL Positioning Manual, XD/XL/XG Software Manual V3.8.0. Dòng **XC cũ** dùng cú pháp timer khác (`OUT T0 K50`): KHÔNG dùng hồ sơ này cho XC.

## 1. Vùng nhớ (XD3; XD-INS tr.22)

| Loại | Vùng | Giữ khi mất điện |
|---|---|---|
| Ngõ vào / ra | X0–X43, Y0–Y27 (tùy model, **bát phân**: X0–X7, X10…) | — |
| Module mở rộng #1 / #2 | X10000–X10077 / X10100… (Y tương tự) | — |
| Relay phụ | M0–M7999 | không |
| | **HM0–HM959** | **có** |
| Cờ hệ thống | SM0–SM2047 | |
| Bước | S0–S1023 / HS0–HS127 | HS có |
| Timer | T0–T575 / HT0–HT95; giá trị đang đếm **TD** / HTD | HT có |
| Counter | C0–C575 / HC0–HC95; giá trị **CD** / HCD | HC có |
| Thanh ghi | D0–D7999 | **không** |
| | **HD0–HD999** | **có** |
| Hệ thống | SD0–SD2047, HSD0–HSD499 | HSD có |
| Flash | FD0–FD5119 (ghi bằng FWRT, giới hạn số lần ghi) | vĩnh viễn |
| Đếm tốc độ cao | HSC0–HSC31, giá trị HSCD (32 bit) | |
| Analog module | ID10000… (vào), QD10000… (ra) | |
| Ghép 16 bit từ bit | DX0, DY0, DM0, DS0 (tương đương K4X0… của FX) | |

Số vào/ra theo model XD3: -16 = 8/8, -24 = 14/10, -32 = 18/14, -48 = 28/20, -60 = 36/24 (XD-HW tr.32).
Tên model: không có **P** = ngõ vào NPN, có P = PNP; R = rơ-le, T = transistor, RT = hỗn hợp.

**"Có H mới giữ"**: D, M, T, C thường đều MẤT khi mất điện. Thông số HMI → HD/HM.

## 2. Cờ hay dùng

| Cờ | Nghĩa |
|---|---|
| SM0 / SM1 | luôn ON / luôn OFF |
| SM2 / SM3 | ON / OFF ở vòng quét đầu |
| SM11 / SM12 / SM13 / SM14 | xung 10 ms / 100 ms / **1 s** / 1 phút |
| SM1000 / SM1020 | Y0 / Y1 đang phát xung (XD-POS tr.13, tr.65) |
| HSD0–HSD1 / HSD4–HSD5 | vị trí trục Y0 / trục 2, 32 bit (XD-POS tr.66) |
| SM160 / SD160 | Modbus COM2 đang chạy / mã kết quả (0 tốt, 101 hết giờ chờ, 401 sai địa chỉ…) (XD-INS tr.336) |
| SD13…SD19 | giây, phút, giờ, ngày, tháng, năm, thứ |

## 3. Cú pháp khác FX cần nhớ

| Việc | Xinje |
|---|---|
| Timer | `TMR T0 K50 K100` = 50 × 100 ms. Đơn vị **chỉ** K1 / K10 / K100. Timer cộng dồn: `TMR_A HT0 K600 K100` |
| Counter | `CNT C0 K10`; 32 bit `DCNT`; đếm xuống `CNT_D` |
| So sánh 32 bit | `DLD=`, `DAND>`, `DOR<`… (**chữ D trước**). Số thực: `ELD=`… |
| `LDD` / `ANDD` / `ORD` | **đọc ngõ vào trực tiếp**, KHÔNG phải so sánh |
| MPS / MRD / MPP | **không có**: viết lại điều kiện ở mỗi dòng |
| Khối chung | `MCS` … `MCR` (không có toán hạng) |
| Bước | `STL S0` … `STLE` (mỗi bước đóng bằng STLE); `SET Sn` chuyển bước; `ST Sn` mở thêm bước song song |
| Chạy 1 lần | đặt `LDP` trước lệnh (cách chắc chắn nhất trên XDPPro) |
| Bit trong word | `D0.5`; chỉ số gián tiếp `D0[D100]` |
| Số thực | `FLT` → `EMUL`/`EDIV` → `INT` |

## 4. Phát xung (XD-POS)

| Lệnh | Cú pháp | Ghi chú |
|---|---|---|
| DRVA | `DRVA vị_trí tần_số tăng_giảm_tốc Y0 Y4` | tuyệt đối, **chạy theo sườn**: một xung kích là chạy hết |
| DRVI | như DRVA | tương đối |
| PLSF | `PLSF tần_số K1 Y0` | chạy theo tốc độ khi còn điều kiện (JOG); tần số âm = ngược; chân chiều cài trong *PLC Config → Pulse* |
| ZRN | `ZRN K1 Y0` | về gốc theo bộ tham số cài trong PLC Config |
| STOP | `STOP Y0 K0` | dừng giữa chừng |

XD3 thường 2 kênh Y0, Y1 tới 100 kHz. Xung 100–200 kHz: trở 500 Ω giữa chân ra và 24 V. Model **rơ-le không phát xung**.

## 5. Đếm tốc độ cao (encoder)

`LD SM0 / CNT_AB HSC0 K999999999` (phải kích liên tục), đọc `DMOV HSC0 D0` hoặc HSCD0. X0, X1: 1 pha tới 80 kHz, 2 pha AB tới 50 kHz; chân khác 10 kHz / 5 kHz (XD-HW tr.116). Hệ số nhân 1/2/4 cài trong cấu hình.

## 6. Modbus RTU (PLC làm Master)

`REGW trạm địa_chỉ giá_trị cổng`, `REGR trạm địa_chỉ số_ô nơi_nhận cổng`. Cổng: K1 = COM1 (RS232), **K2 = COM2 (RS485)**.
Cổng COM mặc định: trạm 1, 19200, 8 bit, 1 stop, Even (XD-INS tr.285). Cài cổng Modbus trong *PLC Configuration → PLC Serial Port*, ghi xuống PLC rồi **tắt/bật nguồn**. Không dùng COM1 cho thiết bị (đó là cổng nạp và cứu PLC).

## 7. Module mở rộng

Cài trong *Module Configuration*, **phải tắt/bật nguồn PLC** mới có tác dụng (XD-MOD tr.38). XD-E4AD: 14 bit 0–16383; giá trị kênh ID10000–ID10003; **công tắc kênh Y10000–Y10003 phải ON** thì kênh mới chạy.

## 8. Thao tác XDPPro (bản V3.8.0 tiếng Anh)

| Việc | Cách làm |
|---|---|
| Dán chương trình dạng chữ | Mở project đúng model → *View → Show Instruction List/Ladder* → Ctrl+V vào cửa sổ lệnh → chuyển lại ladder |
| Tên vùng GROUP | Gõ vào cột Comment của dòng GROUP (chế độ lệnh). **Không dấu** (có dấu hiện thành ?). Hộp Description trên ladder tự xóa dấu cách |
| Ghi chú địa chỉ | *Soft Component Annotation* / *Comment Editor*: nhập/xuất CSV. Bấm Export một lần để biết đúng cột |
| Cài phát xung | *PLC Config → Pulse* |
| Nạp chương trình | *PLC Operation → Download User Program* |
| Xem giá trị khi chạy | *Free Monitor* |
| Biến đặt tên | *POU → Variable Table → Global Variable Table* (có từ V3.7.17); HMI đọc theo địa chỉ nên biến cần lên màn phải ghi địa chỉ cố định |

## 9. Bẫy hay gặp (bộ soát lỗi đã có luật cho các bẫy này)

Chép `ANDD=` của FX; quên đơn vị timer; DRVA dùng như FX (giữ ON); dừng trục bằng tắt điều kiện DRVA; lưu thông số vào D; biến 32 bit chồng ô; một Y OUT hai chỗ; INC/MOV chạy mỗi vòng quét; gõ Y8/Y15 trên XD3-16.
