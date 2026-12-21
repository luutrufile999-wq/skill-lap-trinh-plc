# BẢN ĐẶC TẢ MÁY — Máy băng tải đẩy sản phẩm vào thùng (ví dụ mẫu)

<!--
Ví dụ mẫu của bộ. Địa chỉ theo bản Xinje (io-xinje.csv); bản FX3U đổi theo bảng ở mục 10.
Kiểm: python ../../scripts/dac_ta.py kiem . --io io-xinje.csv --kb kich-ban-xinje.kb
-->

## 1. Thông tin chung

| Mục | Nội dung |
|---|---|
| Tên máy | Máy băng tải đẩy sản phẩm vào thùng |
| Khách hàng | Ví dụ mẫu của Bộ lập trình PLC |
| PLC | Xinje XD3-16T-E (bản thứ hai: Mitsubishi FX3U-32MT/ES) |
| Hồ sơ PLC của bộ | xinje-xd |
| Phần mềm lập trình | XDPPro (bản FX3U: GX Works2) |
| HMI | có: nút Chạy, Dừng/Reset, Xóa đếm, Nạp mặc định; hiện mã lỗi và số đếm; nhập 2 thông số |
| Máy mới hay sửa máy cũ | máy mới |
| Phiên bản đặc tả | 1 |
| Trạng thái | ĐÃ DUYỆT 21/12/2026 |
| Ngày | 21/12/2026 |

## 2. Mô tả máy

### 2.1 Máy làm gì
Băng tải chở sản phẩm tới trạm đẩy. Cảm biến thấy sản phẩm thì dừng băng, xi lanh đẩy sản phẩm sang thùng bên cạnh, rút về, đếm 1, băng chạy tiếp. Đủ số sản phẩm mỗi thùng thì máy dừng và báo "đủ thùng". Công nhân thay thùng rồi bấm Start: bộ đếm tự xóa, máy chạy thùng mới.

### 2.2 Năng suất
Không yêu cầu (giới hạn bởi tốc độ băng và hành trình xi lanh, khoảng 0,8 s mỗi lần đẩy).

### 2.3 Các cụm cơ khí
| Cụm | Làm gì | Vị trí trên máy |
|---|---|---|
| Băng tải | chở sản phẩm, motor qua contactor | dọc máy |
| Trạm đẩy | xi lanh đẩy ngang, có cảm biến gốc và cuối | cuối băng |
| Thùng chứa | nhận sản phẩm | cạnh trạm đẩy |

### 2.4 Nguyên tắc vận hành khách đặt ra
- Chỉ đẩy khi băng đã dừng và xi lanh đang ở gốc.
- Đủ thùng thì dừng, không đẩy thêm; bấm Start là thùng mới.
- Có lỗi thì dừng băng, rút xi lanh về, không tự chạy lại.
- Mất điện: thông số và số đếm trong thùng phải còn.

## 3. Thiết bị

| Thiết bị | Loại / model | Điện áp, kiểu (NPN/PNP, NO/NC) | Số lượng | Nối vào |
|---|---|---|---|---|
| Nút Start | nút nhấn xanh | NO | 1 | X0 |
| Nút Stop / Reset | nút nhấn đỏ | NO | 1 | X1 |
| Nút dừng khẩn | nút nấm đỏ, 2 tiếp điểm | NC, cắt cứng nguồn van và contactor | 1 | X2 |
| Cảm biến sản phẩm | quang phản xạ | NPN, 24 VDC | 1 | X4 |
| Cảm biến xi lanh | cảm biến từ | NPN, 24 VDC | 2 | X5 (gốc), X6 (cuối) |
| Rơ-le nhiệt motor | tiếp điểm 95-96 | NC | 1 | X7 |
| Motor băng tải | contactor K1, qua rơ-le trung gian | cuộn rơ-le 24 VDC | 1 | Y0 |
| Van xi lanh đẩy | van đơn 5/2 hồi lò xo | 24 VDC, có diode | 1 | Y1 |
| Đèn xanh, đèn đỏ, còi | đèn tháp | 24 VDC | 3 | Y2, Y3, Y4 |

## 4. Bảng vào / ra (I/O)

Xem `io-xinje.csv` (bản FX3U: `io-fx3u.csv`).

## 5. Chế độ vận hành

### 5.1 Các chế độ
| Chế độ | Chọn bằng | Mô tả |
|---|---|---|
| Tự động | bấm Start (X0 hoặc HMI M30) | chạy theo chu trình mục 6 tới khi đủ thùng, Stop hoặc lỗi |

### 5.2 Ở chế độ nào được làm gì
| Thao tác | Tự động | Bằng tay | Đang lỗi |
|---|---|---|---|
| Start | được (khi an toàn, đủ thông số) | không có chế độ tay | không |
| Stop / Reset | được | — | được (xóa lỗi khi hết nguyên nhân) |
| Xóa đếm (HMI) | được | — | được |
| Nạp mặc định (HMI) | được | — | được |

## 6. Chu trình tự động

Thanh ghi bước: D300. Bit máy đang chạy: M20.

| Bước | Tên bước | Ngõ ra bật | Chờ điều kiện | Sang bước | Quá giờ | Lỗi |
|---|---|---|---|---|---|---|
| 0 | Băng chạy, chờ sản phẩm | Y0 băng tải | có sản phẩm (X4) và xi lanh ở gốc (X5) | 1 | | |
| 1 | Đẩy sản phẩm | Y1 van đẩy | xi lanh tới cuối (X6) | 2 | thời gian báo kẹt HD1 | 2 |
| 2 | Rút về, đếm 1 | — | xi lanh về gốc (X5) | 0 | thời gian báo kẹt HD1 | 3 |

## 7. Tình huống đặc biệt

| Tình huống | Máy phải làm gì |
|---|---|
| Bấm Stop giữa chu trình | dừng ngay, xi lanh rút về (van tắt), về bước 0 |
| Đập dừng khẩn | tắt băng và van ngay, về bước 0, lỗi 1 |
| Nhả dừng khẩn | đứng yên; bấm Stop/Reset rồi Start |
| Mất điện rồi có điện lại | đứng yên chờ Start; nhớ số sản phẩm/thùng, thời gian báo kẹt, số đã đếm |
| Đủ thùng | dừng, lỗi 6 "đủ thùng"; thay thùng, bấm Start: xóa đếm và chạy |
| Chưa cài thông số (bằng 0) | không cho chạy, lỗi 5; nạp mặc định 12 sản phẩm, 3,0 s |
| Bật máy lần đầu / về gốc | không cần về gốc: xi lanh tự về gốc bằng lò xo |

## 8. An toàn và khóa liên động

| Nguy hiểm / khóa | Cách bảo vệ | Bằng dây cứng hay PLC |
|---|---|---|
| Dừng khẩn | nút nấm NC, tiếp điểm 1 cắt nguồn van và contactor, tiếp điểm 2 về X2 | dây cứng + PLC báo |
| Quá tải motor | rơ-le nhiệt NC về X7 | PLC dừng máy |
| Đẩy khi băng đang chạy | chỉ đẩy ở bước 1, băng chỉ chạy ở bước 0 | PLC |

## 9. Báo lỗi

Thanh ghi mã lỗi cho HMI: D70. Có lỗi: dừng, đèn đỏ, còi ngắt quãng 1 s.

| Mã | Tên lỗi | Phát hiện khi | Máy phản ứng | Reset |
|---|---|---|---|---|
| 1 | Dừng khẩn | X2 = 0 | dừng, về bước 0 | nhả nút rồi bấm Stop/Reset |
| 2 | Kẹt xi lanh khi đẩy | ở bước 1 quá HD1 mà chưa tới cuối X6 | dừng, van tắt | bấm Stop/Reset |
| 3 | Kẹt xi lanh khi rút | ở bước 2 quá HD1 mà chưa về gốc X5 | dừng | bấm Stop/Reset khi đã về gốc |
| 4 | Quá tải motor | X7 = 0 | dừng | hết quá tải rồi bấm Stop/Reset |
| 5 | Chưa cài thông số | HD0 = 0 hoặc HD1 = 0 | không cho chạy | nhập thông số hoặc Nạp mặc định |
| 6 | Đủ thùng | đếm HC0 đạt HD0 | dừng (đèn đỏ, không còi) | thay thùng, bấm Start |

## 10. Thông số

| Địa chỉ | Tên | Đơn vị | Min | Max | Mặc định | Nhớ khi mất điện | Ai được sửa |
|---|---|---|---|---|---|---|---|
| HD0 (FX3U: D200) | Số sản phẩm mỗi thùng | sản phẩm | 1 | 999 | 12 | có | công nhân |
| HD1 (FX3U: D201) | Thời gian báo kẹt xi lanh | 0,1 s | 1 | 999 | 30 (3,0 s) | có | kỹ thuật |
| HC0 (FX3U: C100) | Số đã đếm trong thùng | sản phẩm | — | — | — | có | xóa bằng nút HMI |

## 11. HMI

| Trang | Hiện gì | Bấm / nhập gì |
|---|---|---|
| Vận hành | mã lỗi D70 (bằng chữ), số đã đếm HCD0, đèn chạy | Chạy M30, Dừng/Reset M31, Xóa đếm M32 (có xác nhận) |
| Cài đặt | HD0, HD1 | nhập HD0, HD1; Nạp mặc định M35 (có xác nhận) |

## 12. Tiêu chí nghiệm thu

| Mã | Tình huống | Kết quả mong đợi |
|---|---|---|
| NT1 | Chạy bình thường, đủ 3 sản phẩm | dừng, báo mã 6; bấm Start là thùng mới, đếm về 0 |
| NT2 | Dừng khẩn lúc đang đẩy, nhả ra | dừng ngay, mã 1; nhả ra không tự chạy; Reset rồi Start chạy lại |
| NT3 | Kẹt xi lanh khi đẩy | sau 3 s báo mã 2, còi kêu; hết kẹt Reset được |
| NT4 | Mất điện giữa chu trình | máy đứng yên; thông số và số đếm còn |
| NT5 | Chưa cài thông số | không chạy, mã 5; Nạp mặc định thì chạy được |
| NT6 | Quá tải motor | dừng, mã 4 |

## 13. Câu hỏi còn mở và giả định

| # | Câu hỏi / giả định | Trạng thái |
|---|---|---|
| 1 | Có chế độ chạy tay không? | CHỐT: không cần |
| 2 | Đủ thùng có kêu còi không? | CHỐT: chỉ đèn đỏ, không còi |
| 3 | Bấm Stop giữa lúc đẩy thì làm gì? | CHỐT: dừng ngay, xi lanh tự rút về |

## 14. Lịch sử và xác nhận

| Phiên bản | Ngày | Thay đổi | Khách xác nhận |
|---|---|---|---|
| 1 | 21/12/2026 | Bản đầu (ví dụ mẫu) | đã duyệt 21/12/2026 |

<!-- dau-duyet: 89a737c93b2e -->
