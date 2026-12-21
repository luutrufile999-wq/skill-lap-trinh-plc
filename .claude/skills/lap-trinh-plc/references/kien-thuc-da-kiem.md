# SỔ KIẾN THỨC ĐÃ KIỂM CHỨNG

> **Tra file này TRƯỚC khi mở manual.** Mỗi dòng đã được đối chiếu với manual gốc, có ghi tên manual và trang.
> Số trang là **thứ tự trang trong file PDF** (không phải số in ở chân trang), theo đúng bản manual ghi ở dưới.
> Bản khác (revision khác) có thể lệch vài trang: tìm lại bằng `tai_lieu.py tra`.
>
> **Ký hiệu nguồn (tên manual, bản):**
> - **XD-HW** = Xinje XD/XL Hardware Manual PD01 v1.6
> - **XD-INS** = Xinje XD/XL Instruction Manual
> - **XD-POS** = Xinje XD/XL Positioning Manual
> - **XD-TCP** = Xinje XD/XL TCP/IP Communication Manual
> - **XD-MOD** = Xinje XD Expansion Modules PD04 v1.2.4
> - **FX-HW** = Mitsubishi FX3U Hardware Edition JY997D16501 (bản Y)
> - **FX-PRG** = Mitsubishi FX3S/3G/3GC/3U/3UC Programming Manual JY997D16601 (bản R)
> - **FX-POS** = Mitsubishi FX3 Positioning Control JY997D16801 (bản K)
> - **FX-DATA** = Mitsubishi FX Data Communication JY997D16901 (bản R)
> - **FX-AN** = Mitsubishi FX3 Analog Control JY997D16701 (bản R)
> - **KW3U** = manual PLC Trung Quốc KW3U/KK3U (13 trang, ảnh scan, tiếng Trung)
> - **TS Software Manual** = Xinje TS HMI Software Manual (TouchWin Pro)
>
> **Thêm dòng mới** mỗi khi kiểm chứng xong một con số (nội dung, manual, trang). Không kiểm được thì ghi vào mục 10.

## 1. Ngõ vào và nguồn cảm biến

| Nội dung | Xinje XD | FX3U (Mitsubishi) | Nguồn |
|---|---|---|---|
| Nguồn 24 V cấp cảm biến trên PLC | 200 mA (PLC 10–16 điểm), 400 mA (24 điểm trở lên) | 400 mA (FX3U-16M, -32M), 600 mA (FX3U-48M trở lên) | XD-HW tr.97; FX-HW tr.65 |
| Không được cấp nguồn 24 V bên ngoài vào chân 24V của PLC | Có, manual cấm | Có, manual cấm | XD-HW tr.98; FX-HW tr.6 |
| Kiểu ngõ vào | Tên model không có "P" = NPN (ví dụ XD3-16T-E). Có "P" = PNP | Chọn bằng chân S/S: **sink** (NPN) nối S/S với 24V; **source** (PNP) nối S/S với 0V | XD-HW (bảng model); FX-HW tr.180 |
| Bộ đếm tốc độ cao | Tới 80 kHz (vi sai 1 MHz) | 100 kHz (1 pha) | ghi chú đọc XD-HW; FX-HW tr.219 |

## 2. Ngõ ra

| Nội dung | Xinje XD | FX3U | Nguồn |
|---|---|---|---|
| Relay: điện áp, dòng | ≤250 VAC / ≤30 VDC; **3 A** tải trở, 80 VA tải cảm, đèn 100 W | ≤240 VAC / ≤30 VDC; **2 A/điểm**, 8 A/chung 4 điểm | XD-HW tr.126; FX-HW tr.69 |
| Transistor: dòng | 5–30 VDC; **0,3 A/điểm**, 0,5 A/4 điểm | 5–30 VDC; **0,5 A/điểm**, 0,8 A/chung 4 điểm | XD-HW tr.131; FX-HW tr.71, tr.253 |
| Tải cảm DC | Gắn diode song song cuộn hút: chịu áp ngược 5–10 lần áp tải, dòng thuận lớn hơn dòng tải | (chưa ghi trang) | XD-HW tr.130 |
| Tải cảm AC | Gắn mạch RC: tụ ≈ 0,1 µF, trở 100–200 Ω | (chưa ghi trang) | XD-HW tr.130 |
| Transistor sink / source | Model có chữ T (ví dụ XD3-16T-E) là transistor NPN: tải đấu +24V → tải → Y, chân COM về 0V (theo sơ đồ đấu ra XD3; đối chiếu nhãn PLC) | **MT/ES = transistor sink** (dòng tải chảy VÀO chân Y, COM là cực −); **MT/ESS = transistor source** (dòng chảy RA chân Y, chân chung là +V) | XD-HW (sơ đồ 5); FX-HW tr.50, tr.244 |

## 3. Phát xung (servo / step)

| Nội dung | Xinje XD | FX3U | Nguồn |
|---|---|---|---|
| Kênh xung, tần số | XD3 thường 2 kênh Y0, Y1, tới 100 kHz | Y000–Y002, tới 100 kHz | XD-POS tr.10; FX-POS tr.27 |
| Xung 100–200 kHz | Mắc trở **500 Ω** giữa chân ra và nguồn 24 V | — | XD-POS tr.11 |
| Dòng tải chân xung | — | 10–100 mA (5–24 VDC) với Y000–Y002 | FX-HW tr.71 |
| Cờ đang phát xung | SM1000 = Y0 (Y1: SM1020, mỗi kênh +20) | M8340 = Y000 BUSY (Y001: M8350…) | XD-POS tr.13, tr.65; FX-POS tr.91, tr.110 |
| Cờ xong lệnh | SM1000 tắt khi phát xong | M8029 "Instruction execution complete" | XD-POS tr.65; FX-POS tr.91 |
| Vị trí hiện tại | HSD0–HSD1 (Y0) | D8341, D8340 (Y000, 32 bit) | FX-POS tr.93, tr.109 |
| Thời gian tăng / giảm tốc | Ghi thẳng trong lệnh (DRVI/DRVA có toán hạng tăng giảm tốc) | **D8348 = tăng tốc, D8349 = giảm tốc** (Y000), mặc định 100 ms, 50–5000 ms | FX-POS tr.93, tr.99, tr.100 |
| Tốc độ nền, tốc độ tối đa | — | D8342 tốc độ nền; D8343–D8344 tốc độ tối đa (mặc định 100.000 Hz) | FX-POS tr.93 |
| Dừng phát xung | — | M8349 ON = dừng Y000 | FX-POS tr.91, tr.102 |

## 4. Giữ dữ liệu khi mất điện

| Xinje XD | FX3U | FX3U Trung Quốc KW3U | Nguồn |
|---|---|---|---|
| Chỉ vùng H giữ: HM, HS, HT, HC, HD, HSD (D thường KHÔNG giữ) | M500–M1023 (đổi được bằng tham số), M1024–M7679 cố định giữ; D200–D511 (đổi được), D512–D7999 cố định giữ | Chỉ D200–D1999, M500–M999, S500–S899, C100–C199, C220–C255 | XD-INS tr.17; FX-PRG tr.90, tr.91, tr.95, tr.133; KW3U tr.4 |

## 5. Truyền thông

| Nội dung | Giá trị | Nguồn |
|---|---|---|
| Xinje: tham số mặc định cổng COM | Trạm 1, **19200 bps, 8 bit dữ liệu, 1 stop, Even** | XD-INS tr.285 |
| Xinje: mã kết quả Modbus (SD160 cho COM2, SD151 COM1, SD140 COM0) | 0 đúng; 100 lỗi nhận; **101 hết thời gian chờ**; 180 lỗi CRC; 181 lỗi LRC; 182 sai trạm; 183 tràn bộ đệm gửi; 400 sai mã hàm; **401 sai địa chỉ**; 402 sai độ dài; 403 sai dữ liệu; 404 trạm bận; 405 lỗi bộ nhớ | XD-INS tr.336 |
| Xinje: cờ bận Modbus COM2 | SM160 ON khi đang chạy lệnh, OFF khi xong | XD-INS (mục lệnh COLR…) |
| Xinje Ethernet: IP | Mặc định **tự lấy IP (DHCP)**. Không có DHCP thì dùng 192.168.6.6 / 255.255.255.0 / cổng mạng 192.168.6.1 | XD-TCP tr.12 |
| KW3U: RS485 mặc định | 19200 (manual KW3U), chi tiết khung truyền xem trang | KW3U tr.11 |
| KW3U: cài cổng | D8400/D8401 (cổng 2: D8420/D8421); D8401 bit0 = 1 → Modbus RTU; bit4 = 0 → master | KW3U tr.9, tr.12 |

## 6. Analog

| Nội dung | Giá trị | Nguồn |
|---|---|---|
| Xinje XD-E4AD: độ phân giải | 14 bit: **0–16383** (hoặc −8192–8191) | XD-MOD tr.51 |
| Xinje XD-E4AD module #1: địa chỉ | Giá trị kênh 0–3: ID10000–ID10003. **Công tắc bật kênh: Y10000–Y10003, phải ON thì kênh mới chạy.** Cờ báo lỗi kênh: X10000–X10003. Module #2: ID10100…, Y10100… | XD-MOD tr.53 |
| KW3U: analog trên bo | Vào D6030–D6035, 0–4000 ứng với 0–10 V; ra D7030/D7031 | KW3U tr.10 |

## 7. Lệnh và quy tắc (đã kiểm từ các đợt trước, chưa ghi trang)

- **Xinje TMR có đơn vị:** `TMR T0 K200 K10` nghĩa là 200 × 10 ms = 2 s. Đơn vị K1 = 1 ms, K10 = 10 ms, K100 = 100 ms. (XD-INS, chương lệnh cơ bản)
- **Xinje DRVI/DRVA kích bằng sườn.** Ví dụ: `DRVI HD0 HD2 HD4 Y0 Y4` gồm số xung 32 bit, tần số, thời gian tăng/giảm tốc, chân xung, chân hướng. (XD-POS)
- **Xinje Modbus master:** `REGR K1 K500 K3 D1 K2` nghĩa là trạm, địa chỉ, số lượng, vùng nhận, cổng (K2 = COM2 RS485). (XD-INS chương 6)
- **Double coil:** coil viết sau thắng. (XD-HW Q&A)

## 8. Bẫy riêng của FX3U Trung Quốc loại KW3U

- **Manual KW3U:** dòng cờ M8410 in nhầm cả hai trường hợp là "485-2". Có thể OFF = cổng 1, ON = cổng 2 (chưa chắc).
- **KW3U:** gộp tăng và giảm tốc vào một thanh ghi D8348, khác FX3U thật (D8348 tăng tốc, D8349 giảm tốc).

## 9. Vùng nhớ, timer, counter, model, HMI

| Nội dung | Nguồn |
|---|---|
| FX3U số vào/ra: -16M = 8/8, -32M = 16/16, -48M = 24/24, -64M = 32/32, -80M = 40/40, -128M = 64/64 | FX-HW tr.50 |
| FX3U: X000–X367, Y000–Y367 (248 điểm mỗi loại), tổng vào/ra 256. **Không phải X377** | FX-PRG tr.90 |
| FX3U timer: T0–T191 100 ms; T192–T199 100 ms (chương trình con); T200–T245 10 ms; T246–T249 1 ms cộng dồn; T250–T255 100 ms cộng dồn; T256–T511 1 ms | FX-PRG tr.88, tr.90 |
| FX3U counter: C0–C99 thường; C100–C199 giữ; C200–C234 32 bit, chiều đếm M8200–M8234 | FX-PRG tr.90, tr.107 |
| FX3U MC: mức lồng N0–N7 | FX-PRG tr.87 |
| FX3U TRD: D8018 năm → D0, D8017 tháng → D1, D8016 ngày → D2, D8015 giờ → D3, D8014 phút → D4, D8013 giây → D5, D8019 thứ → D6 (0 = Chủ nhật … 6 = thứ Bảy) | FX-PRG tr.577 |
| FX3U PID: vùng tham số S3 chiếm **25 ô** (20 ô nếu bit 1, 2, 5 của ACT đều 0; **29 ô** nếu tự dò kiểu limit cycle) | FX-PRG tr.478 |
| FX3U bit trong word: `D0.0` | FX-PRG tr.163 |
| FX3U: M8350 = Y001 đang phát xung; D8351, D8350 = vị trí Y001 | FX-POS tr.91, tr.109 |
| FX3U-4AD: 4–20 mA → 0–16000; −10…+10 V → −32000…+32000 | FX-AN tr.98, tr.107 |
| Số vào/ra XD3: -16 = 8/8, -24 = 14/10, -32 = 18/14, -48 = 28/20, -60 = 36/24 (XD-HW tr.32). XD3 lớn nhất: X0–X43 (36 vào), Y0–Y27 (24 ra). XD3-16: X0–X7, Y0–Y7. Module #1: X10000–X10077, Y10000–Y10077 | XD-INS tr.22 |
| XD3 vùng nhớ: M0–M7999, HM0–HM959, S0–S1023, HS0–HS127, T0–T575, HT0–HT95, C0–C575, HC0–HC95, D0–D7999, HD0–HD999, SD0–SD2047, FD0–FD5119, HSC0–HSC31 | XD-INS tr.22 |
| Xinje: tên model **không có chữ P = ngõ vào NPN**, có chữ P = PNP | XD-HW tr.30 |
| Xinje HSC: X0, X1 đếm 1 pha tới **80 kHz**, 2 pha AB tới **50 kHz**; chân X khác 10 kHz / 5 kHz | XD-HW tr.116 |
| Xinje HSD: HSD0–HSD1 xung trục 1 (PULSE_1), HSD4–HSD5 xung trục 2 (mỗi trục 4 ô: 2 ô xung, 2 ô đơn vị quy đổi) | XD-POS tr.66 (đọc bằng `-raw`) |
| Xinje SM1020 = cờ đang phát xung trục 2 | XD-POS tr.65 |
| KW3U/KK3U HSC: C235–C238 1 pha (X0–X3) và C251, C252 2 pha, tối đa **20 kHz**; C251 = X0–X1, C253 = X2–X3; M8198 ON → C251 nhân 4 (M8199 cho C252); dùng C251 rồi thì không dùng C235, C236 | KW3U tr.8 (ảnh) |
| KW3U/KK3U xung: Y0, Y1 tới **200 kHz**; Y2, Y3 tới 50 kHz. M8340 Y0 đang phát, M8349 dừng Y0, M8350 Y1 đang phát | KW3U tr.8 (ảnh) |
| KW3U/KK3U analog: vào D6030–D6035 (AD0–AD5), 0–4000 = 0–10 V, đổi được sang 0–20 mA, NTC; ra D7030, D7031 (DA0, DA1), 0–4000 = 0–10 V | KW3U tr.10 (ảnh) |
| KW3U RS485: 2 cổng độc lập, mặc định giao thức nạp chương trình, khung **19200, 7, E, 1**; cài được MODBUS RTU; **gạt về STOP là tự quay về giao thức nạp**. Cổng 2: D8420 khung truyền, D8421 giao thức | KW3U tr.10 (ảnh) |
| FX3U MODBUS: **chỉ FX3U-485ADP-MB và FX3U-232ADP-MB** chạy được MODBUS (card 485-BD không chạy). Cần FX3U đời 2.40 trở lên. Mã lỗi Modbus ở D8402 (ch1) / D8422 (ch2) | FX-DATA tr.40, tr.52, tr.167 (FX-DATA = `FX_Data_Communication_JY997D16901R`) |
| FX3U HSC: 1 pha tới 100 kHz; 2 pha tới 50 kHz | FX-HW tr.219, tr.44 |
| Xinje HSC: lệnh `CNT_AB HSC0 K…`, giá trị đếm đọc ở **HSCD0** (32 bit) | XD-INS tr.252; chân X0/X1 ví dụ XD3-32 ở XD-HW tr.115 |
| Xinje module mở rộng: cài trong Module Configuration, **phải tắt/bật nguồn PLC** mới có tác dụng | XD-MOD tr.38, tr.57 |
| TouchWin Pro (HMI TS): mật khẩu nạp mặc định **123456**; muốn đọc ngược project về máy phải tích **Allow project upload** khi nạp; ô chữ có tùy chọn đổi byte "High and low" | TS Software Manual tr.19, tr.133 |
| TouchWin Pro, quyền người dùng: mỗi người dùng có một **cờ (Flag bit)**, đăng nhập đúng thì cờ ON; **đưa cờ về OFF là đăng xuất**. Bit nội bộ HMI TS2: **PSB 0~10000** (người dùng tự do dùng); SPSB là bit hệ thống. | TS Software Manual tr.51 (cờ), tr.362 (PSB) |

## 10. Chưa kiểm chứng được (không dùng như sự thật)

- Trở 2 kΩ nối tiếp chân xung khi driver dùng 5 V: tùy từng driver.
- Tùy chọn đổi thứ tự 2 word (32 bit) trên HMI TouchWin Pro: chỉ tìm thấy đổi byte ("High and low", tr.133). (Mật khẩu 123456 và tắt/bật nguồn sau khi cài module đã kiểm, xem mục 5, 6.)
- Địa chỉ thanh ghi biến tần Delta/INVT (H2000/H2001): chỉ là ví dụ, mỗi hãng khác nhau.
