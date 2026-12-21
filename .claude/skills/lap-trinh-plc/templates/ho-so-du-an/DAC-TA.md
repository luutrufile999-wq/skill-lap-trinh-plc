# BẢN ĐẶC TẢ MÁY — <tên máy>

<!--
QUY ƯỚC (AI đọc, khách không cần đọc):
- Đây là tài liệu GỐC của dự án. Code viết THEO bản này. Khách đổi ý: sửa bản này trước, tăng phiên bản, rồi mới sửa code.
- Chỗ còn <…> là chưa điền. Mọi điều AI tự đoán phải ghi ở mục 13 với trạng thái CHỜ và HỎI khách.
- Kiểm: python .claude/skills/lap-trinh-plc/scripts/dac_ta.py kiem du-an/<ten-may>
- Xuất trang cho khách duyệt: python .claude/skills/lap-trinh-plc/scripts/dac_ta.py html du-an/<ten-may>
- Giữ đúng tên cột các bảng: công cụ đọc bảng để vẽ lưu đồ và kiểm.
-->

## 1. Thông tin chung

| Mục | Nội dung |
|---|---|
| Tên máy | <…> |
| Khách hàng | <tên người / xưởng> |
| PLC | <hãng, model đầy đủ trên tem, ví dụ Xinje XD3-16T-E> |
| Hồ sơ PLC của bộ | <xinje-xd / mitsubishi-fx3u / fx3u-trung-quoc-kw3u> |
| Phần mềm lập trình | <XDPPro / GX Works2 / GX Developer> |
| HMI | <model, hoặc "không có"> |
| Máy mới hay sửa máy cũ | <máy mới / sửa máy cũ (có file cũ: …)> |
| Phiên bản đặc tả | 1 |
| Trạng thái | NHÁP |
| Ngày | <ngày> |

## 2. Mô tả máy

### 2.1 Máy làm gì
<Kể như kể cho thợ mới: sản phẩm vào từ đâu, qua những công đoạn nào, ra đâu.>

### 2.2 Năng suất
<số sản phẩm / phút, hoặc "không yêu cầu">

### 2.3 Các cụm cơ khí
| Cụm | Làm gì | Vị trí trên máy |
|---|---|---|
| <…> | <…> | <…> |

### 2.4 Nguyên tắc vận hành khách đặt ra
<!-- Những điều "luôn luôn" / "không bao giờ" mà khách muốn. Ví dụ: không có sản phẩm thì không ép; phải bấm hai tay. -->
- <…>

## 3. Thiết bị

| Thiết bị | Loại / model | Điện áp, kiểu (NPN/PNP, NO/NC) | Số lượng | Nối vào |
|---|---|---|---|---|
| <…> | <…> | <…> | <…> | <X0 / Y0 / nguồn …> |

## 4. Bảng vào / ra (I/O)

Xem `io.csv` (trang trình bày tự chèn bảng này vào đây).

## 5. Chế độ vận hành

### 5.1 Các chế độ
| Chế độ | Chọn bằng | Mô tả |
|---|---|---|
| Tự động | <…> | <…> |

### 5.2 Ở chế độ nào được làm gì
| Thao tác | Tự động | Bằng tay | Đang lỗi |
|---|---|---|---|
| <…> | <được / không> | <được / không> | <được / không> |

## 6. Chu trình tự động

<!--
BẢNG BƯỚC — công cụ vẽ lưu đồ từ bảng này:
- Mỗi dòng là MỘT đường chuyển bước. Bước có nhiều đường đi thì viết nhiều dòng, dòng sau để trống cột "Tên bước" và "Ngõ ra bật".
- "Sang bước": số bước. "Quá giờ": thời gian tối đa ở bước (để trống nếu không có). "Lỗi": mã lỗi ở mục 9 khi quá giờ.
- Bước 0 là bước đứng yên / chờ Start.
-->

Thanh ghi bước: <D300>. Bit máy đang chạy: <M20>.

| Bước | Tên bước | Ngõ ra bật | Chờ điều kiện | Sang bước | Quá giờ | Lỗi |
|---|---|---|---|---|---|---|
| 0 | Đứng yên | — | <bấm Start, không có lỗi> | 1 | | |
| 1 | <…> | <…> | <…> | <…> | <…> | <…> |

## 7. Tình huống đặc biệt

| Tình huống | Máy phải làm gì |
|---|---|
| Bấm Stop giữa chu trình | <dừng ngay / làm hết chu trình rồi dừng> |
| Đập dừng khẩn | <tắt mọi ngõ ra nguy hiểm, về bước 0, báo lỗi> |
| Nhả dừng khẩn | <đứng yên, chờ Reset rồi Start> |
| Mất điện rồi có điện lại | <đứng yên chờ Start; nhớ: thông số, sản lượng …> |
| Bật máy lần đầu / về gốc | <…> |
| <…> | <…> |

## 8. An toàn và khóa liên động

| Nguy hiểm / khóa | Cách bảo vệ | Bằng dây cứng hay PLC |
|---|---|---|
| Dừng khẩn | <nút nấm NC, cắt nguồn …> | dây cứng + PLC báo |
| <…> | <…> | <…> |

## 9. Báo lỗi

Thanh ghi mã lỗi cho HMI: <D70>.

| Mã | Tên lỗi | Phát hiện khi | Máy phản ứng | Reset |
|---|---|---|---|---|
| 1 | Dừng khẩn | <X? = 0> | <tắt mọi ngõ ra, về bước 0> | <nhả nút rồi bấm Reset> |

## 10. Thông số

| Địa chỉ | Tên | Đơn vị | Min | Max | Mặc định | Nhớ khi mất điện | Ai được sửa |
|---|---|---|---|---|---|---|---|
| <…> | <…> | <…> | <…> | <…> | <…> | <có / không> | <công nhân / kỹ thuật> |

## 11. HMI

<!-- Không có HMI thì ghi "Không có HMI" và xóa bảng. -->
| Trang | Hiện gì | Bấm / nhập gì |
|---|---|---|
| <…> | <…> | <…> |

## 12. Tiêu chí nghiệm thu

<!-- Mỗi dòng là một tình huống phải chạy đúng. Kịch bản thử (kich-ban.kb) đặt tên KICH_BAN bắt đầu bằng mã, ví dụ "KICH_BAN NT1. Chạy bình thường". Công cụ kiểm mọi mã đều có kịch bản. -->

| Mã | Tình huống | Kết quả mong đợi |
|---|---|---|
| NT1 | Chạy bình thường hết chu trình | <…> |
| NT2 | Dừng khẩn giữa chừng, nhả ra | <máy đứng yên, không tự chạy lại> |
| NT3 | Mất điện giữa chu trình | <…> |

## 13. Câu hỏi còn mở và giả định

<!-- Trạng thái: CHỜ (chưa hỏi / khách chưa trả lời) hoặc CHỐT: <câu trả lời>. Còn dòng CHỜ thì KHÔNG được viết code. -->

| # | Câu hỏi / giả định | Trạng thái |
|---|---|---|
| 1 | <…> | CHỜ |

## 14. Lịch sử và xác nhận

| Phiên bản | Ngày | Thay đổi | Khách xác nhận |
|---|---|---|---|
| 1 | <ngày> | Bản đầu | <chưa> |
