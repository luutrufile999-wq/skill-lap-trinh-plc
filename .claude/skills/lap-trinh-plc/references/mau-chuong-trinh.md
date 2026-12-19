# MẪU CẤU TRÚC VÀ MẪU MẠCH

Mỗi mẫu viết cho **Xinje (XDPPro)** và **FX3U (GX Works2)**. Chỗ khác nhau đánh dấu ⚠.
Trước khi dùng mẫu cho máy thật: chạy `kiem_tra.py` và `mo_phong.py`.

---

## 1. Khung chương trình chia vùng

Thứ tự vùng = thứ tự quét. Mỗi vùng một dải địa chỉ riêng: nhìn địa chỉ là biết thuộc vùng nào.

| Vùng | Nội dung | M | D | T | C |
|---|---|---|---|---|---|
| 01 KHỞI TẠO | vòng quét đầu, nạp mặc định, chép thông số | M0–M9 | D0–D9 | | |
| 02 AN TOÀN | gom các tín hiệu an toàn thành 1 bit "được phép chạy" | M10–M19 | | | |
| 03 CHẾ ĐỘ | Auto/Tay, chạy/dừng tự giữ | M20–M39 | | | |
| 04–09 CƠ CẤU | mỗi cơ cấu / mỗi trạm một vùng | M100–M199, M200–M299… | D100–… | T0–T19, T20–T39… | C0–C9… |
| 10 TRÌNH TỰ | chu trình tự động (thanh ghi bước) | M300–M399 | D300 = số bước | T100–T149 | |
| 11 BÁO LỖI | nhớ lỗi, reset, mã lỗi cho HMI | M500–M599 (Xinje) / M600–M699 (FX: tránh M500+ vì là vùng giữ) | D70 = mã lỗi | T200–T239 | |
| 12 TRUYỀN THÔNG | Modbus biến tần… | | D400–D499 | | |
| 13 NGÕ RA | **mọi `OUT Y…` ở đây**, mỗi Y một chỗ | | | | |
| Thông số HMI | | Xinje HM0–…; FX M500+ (giữ) | Xinje **HD0–…**; FX **D200–…** (giữ) | | |

⚠ Xinje: bọc mỗi vùng bằng `GROUP … GROUPE`, tên vùng **không dấu** gõ ở cột Comment của dòng GROUP. FX3U (GX Works2) không có GROUP: dùng dòng ghi chú (statement) hoặc tách program file.

⚠ Vùng giữ khi mất điện: Xinje **chỉ** các vùng có chữ H (HD, HM, HC, HT, HS). FX3U mặc định giữ D200–D7999, M500–M7679, C100–C199 (đổi được bằng tham số). FX3U Trung Quốc KW3U: chỉ D200–D1999, M500–M999 (xem hồ sơ).

---

## 2. Vùng an toàn — gom thành một bit

```
; Xinje                         ; FX3U
LD   X2      ; dừng khẩn NC     LD   X2
AND  X7      ; rơ-le nhiệt NC   AND  X7
AND  X10     ; cửa đóng NC      AND  X10
OUT  M10     ; M10 = AN TOÀN    OUT  M10
```
Mọi lệnh chạy đều `AND M10`. Kịch bản thử: `DAT X2=0` → mọi ngõ ra nguy hiểm về 0.

## 3. Chạy / dừng tự giữ (không tự chạy lại)

```
LD   X0      ; Start (hoặc OR M20 nút HMI)
OR   M20     ; tự giữ
ANI  X1      ; Stop
AND  M10     ; an toàn
ANI  M590    ; có lỗi thì nhả
OUT  M20     ; M20 = máy đang chạy (vùng KHÔNG giữ → mất điện là dừng)
```
Giống nhau ở hai hãng. Nút HMI: dùng bit riêng (ví dụ M30 = Start HMI) rồi `OR M30` ở dòng đầu.

## 4. Chu trình tự động bằng thanh ghi bước (khuyên dùng, dễ đọc, dễ mô phỏng)

D300 = số bước. Mỗi dòng mở đầu bằng `LD M20 / AND= D300 Kn`. Xong bước thì `MOV` số bước kế.

```
; Bước 0: chờ, có sản phẩm thì sang bước 1
LD   M20
AND= D300 K0
AND  X4              ; cảm biến có sản phẩm
MOV  K1 D300

; Bước 1: đẩy xi lanh tới cuối
LD   M20
AND= D300 K1
OUT  M101            ; M101 = lệnh đẩy (Y1 OUT ở vùng NGÕ RA)
LD   M20
AND= D300 K1
AND  X6              ; tới cuối
MOV  K2 D300

; Bước 2: rút về gốc rồi quay lại bước 0
LD   M20
AND= D300 K2
AND  X5              ; đã về gốc
MOV  K0 D300

; Dừng máy → về bước 0
LDI  M20
MOV  K0 D300
```
⚠ Lệnh `OUT M101` ở bước 1 và nếu bước khác cũng cần đẩy → **không** OUT M101 lần nữa; viết `LD= D300 K1 / OR= D300 K5 / OUT M101` một chỗ.

Cách khác: STL. Xinje `STL S0 … STLE` (mỗi bước đóng bằng STLE), FX3U `STL S0 … RET` (một RET cuối khối). Trong STL được phép OUT cùng một Y ở các bước khác nhau.

## 5. Xi lanh 2 cảm biến có báo lỗi quá giờ

```
; Xinje                                  ; FX3U
LD   M101          ; đang ra lệnh đẩy     LD   M101
ANI  X6            ; chưa tới cuối        ANI  X6
TMR  T200 HD5 K100 ; HD5 = 30 → 3,0 s     OUT  T200 D205      ; ⚠ T200–T245 là 10 ms!
LD   T200                                 LD   T200
SET  M501          ; lỗi kẹt xi lanh      SET  M601
```
⚠ **FX3U: đơn vị timer nằm ở số timer** (T0–T199 = 100 ms, T200–T245 = 10 ms, T246–T249 1 ms cộng dồn, T250–T255 100 ms cộng dồn, T256–T511 1 ms). Mẫu trên phía FX dùng T200 nên D205 = 300 mới là 3 s; muốn 100 ms thì chọn T0–T199. **Xinje: đơn vị nằm trong lệnh** (K1 / K10 / K100).

## 6. Báo lỗi: nhớ lỗi, reset, mã lỗi cho HMI

```
; nhớ lỗi (SET), nút Reset xóa khi nguyên nhân đã hết
LDI  X2
SET  M500           ; dừng khẩn đã nhấn
LD   T200
SET  M501           ; kẹt xi lanh
LD   X1             ; Stop / Reset
ANI  T200
RST  M501
LD   X1
AND  X2
RST  M500
; có lỗi bất kỳ
LD   M500
OR   M501
OUT  M590
; mã lỗi cho HMI (lỗi quan trọng viết SAU để thắng)
LD   SM0            ; ⚠ FX3U: M8000
MOV  K0 D70
LD   M501
MOV  K2 D70
LD   M500
MOV  K1 D70
```
HMI: thanh báo lỗi đọc D70 (0 = không lỗi, 1 = "DỪNG KHẨN", 2 = "Kẹt xi lanh"…).

## 7. Đèn nháy, còi ngắt quãng

```
LD   M590
AND  SM13          ; ⚠ FX3U: M8013 (xung 1 s)
OUT  Y4            ; còi kêu ngắt quãng khi có lỗi
```

## 8. Đếm sản phẩm

```
; Xinje                              ; FX3U
LDP  X4                              LD   X4
CNT  HC0 HD1   ; HC giữ khi mất điện OUT  C100 D201   ; C100–C199 giữ khi mất điện
LD   M31       ; nút xóa (HMI)       LD   M31
RST  HC0                             RST  C100
```
⚠ Counter đếm theo sườn lên của điều kiện. Mỗi counter chỉ kích ở **một** chỗ.
Giá trị đang đếm: Xinje `HCD0` (HC0) / `CD0` (C0); FX3U đọc thẳng `C100` như thanh ghi.

## 9. Thông số từ HMI, giữ khi mất điện, đổi đơn vị

```
; Xinje: HMI nhập HD0 (đơn vị 0,1 s); timer 100 ms dùng thẳng HD0
LD   M101
TMR  T1 HD0 K100
; Nạp mặc định một lần (nút trên HMI, không dùng SM2 vì sẽ đè thông số mỗi lần bật máy)
LDP  M35
MOV  K30 HD0
```
⚠ FX3U: thông số ở D200+; timer 100 ms là T0–T199: `OUT T1 D200`.
⚠ Không ghi thông số mặc định dưới SM2/M8002 nếu thông số nằm vùng giữ: mỗi lần bật máy sẽ mất giá trị khách đã chỉnh.

## 10. Biến tần qua RS485 Modbus (Xinje làm Master)

```
LDP  SM13                    ; mỗi 1 s
ORP  M20                     ; và ngay khi bấm chạy
ORF  M20                     ; và khi dừng
OUT  M40
LD   M40
REGW K1 H2001 D10 K2         ; trạm 1, thanh ghi tần số, giá trị D10, cổng COM2
REGW K1 H2000 D11 K2         ; trạm 1, thanh ghi lệnh
LD<> SD160 K0                ; mã kết quả COM2: 0 = tốt, 101 = hết thời gian chờ
OUT  M510                    ; lỗi truyền thông
```
⚠ Địa chỉ H2000/H2001 và giá trị lệnh **khác nhau theo hãng biến tần**: tra manual biến tần. Bật "dừng khi mất truyền thông" trên biến tần.
⚠ FX3U: Modbus cần FX3U-485ADP-MB (card 485-BD không chạy Modbus), lệnh ADPRW. Cú pháp ADPRW chưa có trong sổ kiến thức: tải manual MODBUS của FX3 và tra trước khi viết.

## 11. Chạy tới vị trí (servo / step)

```
; Xinje: DRVA chạy theo SƯỜN, chỉ ra lệnh khi trục đứng yên
LD   M20
AND= D300 K3
ANI  SM1000                      ; Y0 không bận
DRVA K400 D1035 K100 Y0 Y4       ; vị trí, tần số Hz (32 bit), tăng/giảm tốc ms, chân xung, chân chiều
LD   M20
AND= D300 K3
DAND= HSD0 K400                  ; ⚠ so sánh 32 bit Xinje: chữ D TRƯỚC
MOV  K4 D300

; FX3U: DDRVA phải GIỮ điều kiện tới khi xong; xong thì M8029 ON
LD   M20
AND= D300 K3
DDRVA K400 D1035 Y0 Y4
LD   M20
AND= D300 K3
ANDD= D8340 K400                 ; ⚠ so sánh 32 bit FX: chữ D SAU
MOV  K4 D300
```
⚠ Xinje dừng giữa chừng bằng `STOP Y0 K0`; tắt điều kiện DRVA không dừng trục. FX3U tắt điều kiện là dừng; tăng/giảm tốc ở D8348/D8349 (KW3U: chỉ D8348).
⚠ Xinje: chân chiều của PLSF cài trong *PLC Config → Pulse*, không ghi trong lệnh.

## 12. Đổi analog ra đơn vị kỹ thuật

```
; Xinje XD-E4AD: 0–16383 → 0–1000 (0,0–100,0 %); phải bật công tắc kênh Y10000 thì kênh mới chạy
LD   SM2
SET  Y10000
LD   SM0
MUL  ID10000 K1000 D100          ; kết quả 32 bit ở D100–D101
DDIV D100 K16383 D110            ; D110 = 0–1000
```
⚠ FX3U-4AD: 4–20 mA → 0–16000. KW3U analog trên bo: D6030–D6035, 0–4000 = 0–10 V.

## 13. Vùng ngõ ra (cuối chương trình)

```
LD   M101                 ; lệnh đẩy từ trình tự
OR   M150                 ; hoặc chạy tay
AND  M10                  ; an toàn
OUT  Y1                   ; van đẩy: MỘT chỗ duy nhất
```
Mỗi Y chỉ một `OUT`. Muốn điều khiển từ nhiều nơi: các nơi đó bật M riêng, ở đây OR lại.

## 14. Đảo chiều motor có khóa chéo và thời gian trễ

```
LDI  Y5                   ; Xinje
TMR  T10 K5 K100          ; T10 ON khi Y5 đã tắt đủ 0,5 s
LD   M72                  ; lệnh nâng
AND  T10
ANI  Y5                   ; khóa chéo
OUT  Y4                   ; nâng
```
(FX3U: `OUT T10 K5` với T10 thuộc nhóm 100 ms.) Khóa cứng thêm bằng tiếp điểm phụ contactor.
