# HƯỚNG DẪN VẬN HÀNH — Máy băng tải đẩy sản phẩm vào thùng

## 1. Trước khi chạy
- [ ] Có khí nén cho xi lanh đẩy.
- [ ] Thùng rỗng đã đặt đúng chỗ cạnh trạm đẩy.
- [ ] Nút dừng khẩn đã nhả (xoay theo chiều mũi tên).
- [ ] Trên màn HMI không báo lỗi (trừ "đủ thùng").

## 2. Chạy máy
1. Bấm **Start** (nút xanh hoặc nút CHẠY trên màn). Đèn xanh sáng, băng chạy.
2. Máy tự đẩy từng sản phẩm vào thùng và đếm. Số đã đếm hiện trên màn.
3. Đủ số sản phẩm mỗi thùng: máy dừng, đèn đỏ sáng, màn báo **"đủ thùng"**.
4. Thay thùng rỗng, bấm **Start**: số đếm về 0, máy chạy thùng mới.

## 3. Dừng máy
- **Dừng bình thường:** bấm **Stop** (nút đỏ hoặc nút DỪNG trên màn). Máy dừng ngay, xi lanh tự rút về.
- **Khẩn cấp:** đập nút dừng khẩn. Băng và xi lanh mất điện ngay.
- Chạy lại sau dừng khẩn: nhả nút → bấm **Stop/Reset** → bấm **Start**.

## 4. Đèn báo
| Đèn / còi | Nghĩa |
|---|---|
| Đèn xanh sáng | máy đang chạy |
| Đèn đỏ sáng, không còi | đủ thùng, hoặc chưa cài thông số |
| Đèn đỏ sáng, còi kêu ngắt quãng | có lỗi, xem bảng 5 |

## 5. Lỗi thường gặp và cách xử lý
| Mã trên màn | Nguyên nhân | Cách xử lý |
|---|---|---|
| 1 | Đang nhấn dừng khẩn | Nhả nút dừng khẩn, bấm Stop/Reset |
| 2 | Xi lanh đẩy không tới cuối (kẹt, thiếu khí) | Tắt máy, gỡ kẹt, kiểm khí nén, bấm Stop/Reset |
| 3 | Xi lanh không về gốc | Gỡ kẹt cho xi lanh về hẳn, bấm Stop/Reset |
| 4 | Motor băng quá tải | Kiểm băng có bị kẹt không, chờ rơ-le nhiệt nguội, bấm Stop/Reset. Lặp lại nhiều lần: báo kỹ thuật |
| 5 | Chưa cài số sản phẩm / thời gian | Vào trang Cài đặt nhập lại, hoặc bấm Nạp mặc định |
| 6 | Đủ thùng | Thay thùng, bấm Start |

## 6. Thông số được phép chỉnh
| Thông số | Chỉnh ở đâu | Giá trị thường dùng |
|---|---|---|
| Số sản phẩm mỗi thùng | màn HMI, trang Cài đặt | 12 |
| Thời gian báo kẹt (0,1 s) | màn HMI, trang Cài đặt (kỹ thuật) | 30 = 3,0 giây |

## 7. Không được làm
- Không đưa tay vào trước xi lanh đẩy khi máy đang chạy.
- Không chèn, nối tắt cảm biến hoặc nút dừng khẩn.
- Không tự chỉnh thời gian báo kẹt nếu không phải kỹ thuật.

Gặp lỗi lạ: ghi lại **mã lỗi, đèn nào sáng, lúc đang làm gì**, báo kỹ thuật.
