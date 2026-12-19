# AN TOÀN VÀ CẢNH BÁO CỦA NGƯỜI LÀM NGHỀ

Dùng ở bước khảo sát (để hỏi) và bước tự kiểm (để soát). Con số có nguồn ở `kien-thuc-da-kiem.md`.

## 1. Bắt buộc với mọi máy

| # | Điều | Vì sao / cách làm |
|---|---|---|
| A1 | **Dừng khẩn đi dây cứng** | Nút dừng khẩn (NC, nấm đỏ, tự giữ) cắt trực tiếp nguồn cơ cấu nguy hiểm (contactor động lực, nguồn van). PLC chỉ nhận một tiếp điểm phụ để báo và để chương trình về trạng thái an toàn. Không bao giờ chỉ dựa vào PLC. |
| A2 | **Tín hiệu an toàn dùng tiếp điểm thường đóng (NC)** | Dừng khẩn, rơ-le nhiệt, công tắc cửa, giới hạn hành trình: bình thường = ON. Đứt dây = OFF = máy dừng. Trong chương trình dùng `LD X…` (có tín hiệu mới cho chạy). |
| A3 | **Nhả dừng khẩn không tự chạy lại** | Lệnh chạy phải là tự giữ bị ngắt bởi an toàn; muốn chạy lại phải bấm Start. Không dùng SET mà không có RST theo an toàn. |
| A4 | **Có điện lại không tự chạy** | Bit chạy để ở vùng KHÔNG giữ (M, không phải HM / M500+). Chỉ thông số và bộ đếm sản lượng mới để vùng giữ. |
| A5 | **Mỗi cơ cấu có báo lỗi quá giờ** | Xi lanh ra mà không tới cảm biến cuối sau T giây → lỗi, dừng, báo. Không có thì máy treo im lặng. |
| A6 | **Hai chiều ngược nhau phải khóa chéo** | Nâng/hạ, thuận/nghịch, JOG+/JOG−: khóa chéo trong chương trình (`ANI` lẫn nhau) VÀ khóa cứng bằng tiếp điểm phụ contactor nếu là motor. Đổi chiều nên có thời gian trễ (ví dụ 0,5 s; theo khuyến cáo của motor/biến tần đang dùng). |
| A7 | **Chạy tay vẫn giữ an toàn** | Chế độ tay vẫn qua dừng khẩn, giới hạn hành trình, khóa chéo. Nút chạy tay dùng kiểu "giữ mới chạy" (nhả là dừng). |
| A8 | **Giới hạn hành trình cứng cho trục** | Servo/step/bàn nâng có công tắc giới hạn hai đầu, đi dây vào driver hoặc cắt nguồn, không chỉ báo PLC. |

## 2. Điện và đấu dây (hỏi khi khảo sát, ghi vào bản bàn giao)

| Mục | Nội dung |
|---|---|
| Kiểu ngõ vào | Xinje: tên model **không có P = NPN** (cảm biến NPN), có P = PNP. FX3U: chọn bằng chân **S/S** (sink: S/S nối 24V, dùng cảm biến NPN; source: S/S nối 0V, dùng PNP). Cảm biến sai kiểu thì không lên tín hiệu. |
| Nguồn 24 V trên PLC | Dòng có hạn: Xinje 200 mA (PLC 10–16 điểm) / 400 mA (24 điểm trở lên); FX3U-16M/32M 400 mA, 48M trở lên 600 mA. Nhiều cảm biến thì dùng nguồn 24 V riêng. **Không cấp nguồn ngoài vào chân 24V của PLC.** |
| Ngõ ra rơ-le | Xinje 3 A tải trở; FX3U 2 A/điểm, 8 A/chung 4 điểm. Tải lớn hơn → qua rơ-le trung gian / contactor. Rơ-le **không phát xung** servo/step và mòn nếu đóng cắt liên tục nhanh. |
| Ngõ ra transistor | Xinje 0,3 A/điểm; FX3U 0,5 A/điểm. Chỉ dùng điện DC. Van, rơ-le dòng lớn → qua rơ-le trung gian. |
| Tải cảm DC (cuộn van, rơ-le) | Gắn **diode** song song cuộn (chịu áp ngược 5–10 lần áp tải). Tải cảm AC: mạch RC (≈0,1 µF + 100–200 Ω). |
| Phát xung 100–200 kHz (Xinje) | Mắc trở 500 Ω giữa chân ra và nguồn 24 V. |
| RS485 | Cáp xoắn đôi chống nhiễu, đi nối tiếp (không hình sao), trở 120 Ω ở cuối đường, tách xa dây động lực. Không truyền được: thử đảo A/B. |
| Biến tần qua RS485 | **Bật "dừng khi mất truyền thông"** trên biến tần. Không bật thì đứt dây motor vẫn chạy theo lệnh cuối. |

## 3. Chương trình (công cụ bắt được phần lớn, nhưng vẫn soát)

| Lỗi | Hậu quả | Cách đúng |
|---|---|---|
| Một cuộn `OUT` ở hai chỗ | Chỉ chỗ viết sau cùng có tác dụng | Gộp điều kiện, hoặc M trung gian rồi OUT một chỗ |
| Một timer chạy ở hai chỗ | Chỗ OFF xóa timer mỗi vòng quét → không bao giờ xong | Mỗi timer một chỗ |
| `INC`, `ADD D0 K1 D0`, `ALT` không có sườn | Chạy mỗi vòng quét (vài ms) → số tăng vọt | Kích bằng `LDP` (FX: hoặc `INCP`) |
| Lẫn 16/32 bit | `DMUL D0…` đọc cả D0–D1; kết quả `MUL` chiếm 2 ô; `DIV` ô sau là số dư | Biến 32 bit cách nhau ≥ 2 ô; số nhập 16 bit dùng MUL |
| Thông số HMI để ở vùng không giữ | Tắt máy là mất | Xinje HD/HM; FX3U D200+ / M500+ |
| Ghi Flash (FWRT) dưới SM0 | Hỏng Flash (giới hạn số lần ghi) | Chỉ ghi khi bấm nút Lưu (`LDP`) |
| So sánh `=` với giá trị chạy nhanh (vị trí, nhiệt độ) | Có thể "nhảy qua" không bao giờ bằng | Dùng `>=` / `<=` |
| Xinje: DRVA/DRVI chạy theo **sườn**; FX3U: DDRVA phải **giữ** điều kiện | Chép nguyên logic giữa hai hãng là sai | Xem `chuyen-doi-fx3u-xinje.md` |
| Chương trình con không được gọi | Các OUT bên trong **giữ nguyên trạng thái cũ** | Tắt các ngõ ra trước khi thôi gọi |
| Modbus gửi liên tục mỗi vòng quét | Nghẽn đường truyền | Gửi theo xung (1 s, hoặc khi có thay đổi) |

## 4. Những yêu cầu của khách cần cảnh báo (không im lặng làm theo)

- "Bỏ dừng khẩn cho gọn" / "dừng khẩn chỉ vào PLC" → giải thích A1, đề nghị cách đúng.
- "Mất điện có lại thì chạy tiếp luôn" → nguy hiểm cho người đang sửa máy. Đề nghị: có điện lại thì chờ Start; nếu thật sự cần chạy tiếp, phải có đèn/còi báo trước vài giây và khách chịu trách nhiệm.
- "Bấm Start ở HMI là chạy, không cần nút thật" → được, nhưng dừng khẩn vẫn phải là nút thật.
- "Cho chạy tay không cần khóa" → đề nghị giữ khóa chéo và giới hạn hành trình.
- "Dùng PLC rơ-le để chạy step" → không phát xung được, đổi model T.
- Tải vượt dòng ngõ ra → bắt buộc rơ-le trung gian.

## 5. Câu chốt khi bàn giao

"Chương trình đã qua soát lỗi và mô phỏng N kịch bản. Mô phỏng chưa thay được chạy thử thật: anh/chị nạp và chạy thử theo checklist, chạy không tải trước, có người đứng ở nút dừng khẩn."
