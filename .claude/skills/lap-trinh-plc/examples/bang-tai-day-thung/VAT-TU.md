# DANH SÁCH VẬT TƯ — Máy băng tải đẩy sản phẩm vào thùng

> Tạo tự động từ `io.csv`. **AI kiểm lại với mục 3 (Thiết bị) của DAC-TA.md** và hỏi khách những gì đã có sẵn.

| # | Vật tư | Quy cách | SL | Ghi chú |
|---|---|---|---|---|
| 1 | PLC | XD3-16T-E (bản thứ hai: Mitsubishi FX3U-32MT/ES) | 1 | đúng model trong đặc tả |
| 2 | Bộ nguồn 24 VDC | ≥ tổng dòng tải × 1,3 | 1 | cho ngõ ra, HMI |
| 3 | CB 2 cực | theo dòng tủ | 1 | cắt cả L và N |
| 4 | Cầu chì / CB nhỏ cho mạch 24 V |  | 1 |  |
| 5 | Nút nhấn / công tắc | NO hoặc NC theo bảng ngõ vào | 2 |  |
| 6 | Rơ-le nhiệt motor | theo dòng định mức motor, tiếp điểm NC 95-96 | 1 | lắp sau contactor |
| 7 | Nút dừng khẩn | nấm đỏ, tự giữ, **2 tiếp điểm NC** | 1 | một cắt nguồn cơ cấu, một về PLC |
| 8 | Cảm biến NPN 3 dây | 24 VDC | 3 | xem loại cụ thể ở DAC-TA mục 3 |
| 9 | Rơ-le trung gian + đế | cuộn 24 VDC | 1 |  |
| 10 | Diode 1N4007 |  | 2 | song song mỗi cuộn DC (cuộn rơ-le và cuộn van DC) |
| 11 | Van điện từ | theo DAC-TA mục 3 | 1 |  |
| 12 | Đèn báo | theo DAC-TA mục 3 | 2 |  |
| 13 | Còi | theo DAC-TA mục 3 | 1 |  |
| 14 | Contactor | theo DAC-TA mục 3 | 1 |  |
| 15 | Dây tín hiệu | 0,5–0,75 mm² | — | theo thực tế |
| 16 | Cầu đấu, ray DIN, máng dây |  | — | theo tủ |
