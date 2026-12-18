# CHUYỂN CHƯƠNG TRÌNH GIỮA FX3U (GX Works2) VÀ XINJE XD (XDPPro)

Dùng khi khách có chương trình cũ của hãng này và muốn chạy trên hãng kia. Chuyển xong **vẫn chạy đủ kiểm 3 lớp** với hồ sơ của PLC mới.

## 1. Tám điều phải nhớ

| # | Câu dễ nhớ | FX3U | Xinje XD |
|---|---|---|---|
| 1 | "Bỏ 80, thêm S" | `M8000` `M8002` `M8013` | `SM0` `SM2` `SM13` |
| 2 | "Đơn vị nằm trong lệnh, không nằm trong số timer" | `OUT T0 K50` (T0–T199 = 100 ms) | `TMR T0 K50 K100` |
| 3 | "Counter đổi OUT thành CNT" | `OUT C0 K10` | `CNT C0 K10` |
| 4 | "So sánh 32 bit: chữ D đứng TRƯỚC" ⚠ bẫy lớn nhất | `LDD=` `ANDD=` `ORD=` | `DLD=` `DAND=` `DOR=` |
| 5 | "Không có ngăn xếp" | `MPS` / `MRD` / `MPP` | không có: mỗi nhánh viết một dòng, lặp lại điều kiện chung |
| 6 | "DRVA chỉ cần cái hích" | `DDRVA` phải giữ ON suốt lúc chạy | `DRVA` chạy theo sườn, thêm toán hạng tăng/giảm tốc, thêm `ANI SM1000` |
| 7 | "Có H mới giữ" | D200–D7999 tự giữ | chỉ `HD` `HM` `HT` `HC` `HS` giữ |
| 8 | "Trang thành GROUP" | nhiều program file | một chương trình, chia `GROUP … GROUPE` |

Giữ nguyên: `LD LDI AND ANI OR ORI OUT SET RST ANB ORB LDP LDF PLS PLF MOV DMOV ADD SUB CMP INC DEC`, so sánh 16 bit `LD= AND> …`, X/Y bát phân.
Ở Xinje, `LDD`/`ANDD`/`ORD` là **đọc ngõ vào trực tiếp** — chép nguyên `ANDD= D8340 K400` là sai nghĩa hoàn toàn.

## 2. Bảng địa chỉ

| FX3U | Xinje XD | Ghi chú |
|---|---|---|
| M8000 / M8001 / M8002 | SM0 / SM1 / SM2 | |
| M8011–M8014 | SM11–SM14 | xung 10 ms / 100 ms / 1 s / 1 phút |
| D8000… | SD… | thanh ghi hệ thống (không ánh xạ 1-1, tra manual) |
| M8340 (Y0 đang phát xung) | **SM1000** | ngoại lệ |
| D8340 (vị trí Y0, 32 bit) | **HSD0** | ngoại lệ |
| K4M0, K4X0, K4Y0 | DM0, DX0, DY0 | |
| D200–D7999 (giữ) | HD0–HD999 | |
| M500… (giữ) | HM0… | |
| T250–T255 (cộng dồn) | HT + `TMR_A` | |
| C100–C199 (giữ) | HC | |
| C200–C234 (32 bit) | `DCNT Cn` | |

## 3. Bảng lệnh

| FX3U | Xinje | Khác ở đâu |
|---|---|---|
| `OUT T0 K50` | `TMR T0 K50 K100` | thêm đơn vị |
| `OUT T250 K50` | `TMR_A HT0 K50 K100` | |
| `OUT C0 K10` | `CNT C0 K10` | |
| `LDD= D0 K100` | `DLD= D0 K100` | |
| `MPS … MPP` | (tách dòng) | |
| `DPLSV D1000 Y0 Y4` | `PLSF D1000 K1 Y0` | K1 = bộ tham số xung; chân chiều cài trong *PLC Config → Pulse* |
| `DDRVA K400 D1035 Y0 Y4` | `DRVA K400 D1035 K100 Y0 Y4` | thêm tăng/giảm tốc; theo sườn |
| `DDRVI` | `DRVI` | |
| `DZRN` | `ZRN K1 Y0` | tham số về gốc cài trong PLC Config |
| (tắt điều kiện để dừng) | `STOP Y0 K0` | |
| `DEMUL`, `DEDIV` | `EMUL`, `EDIV` | |
| `MOVP`, `INCP` | `LDP` + `MOV` / `INC` | |
| `MC N0 M100` / `MCR N0` | `MCS` / `MCR` | |
| `STL … RET` | `STL … STLE` (mỗi bước) | |

## 4. Quy trình chuyển

1. Xuất chương trình cũ ra dạng danh sách lệnh (List). Nếu chỉ có file project, nhờ khách xuất, hoặc khách chụp màn hình ladder.
2. Chạy `kiem_tra.py` với **hồ sơ PLC CŨ** trên bản gốc: tìm lỗi sẵn có (cuộn kép, timer trùng, 16/32 bit…) để báo khách trước — lỗi cũ không phải lỗi do chuyển.
3. Viết kịch bản mô phỏng cho bản gốc (theo cách máy đang chạy), chạy với hồ sơ cũ.
4. Chuyển theo bảng trên. Đổi ngõ vào/ra nếu model mới ít chân hơn (ví dụ Y15 → Y5 trên XD3-16), ghi vào `io.csv`.
5. Chạy `kiem_tra.py` với **hồ sơ mới** (luật bẫy sẽ bắt các lệnh kiểu cũ còn sót), rồi chạy **cùng file kịch bản** với hồ sơ mới: kết quả phải giống bản gốc (trừ lỗi đã sửa có chủ đích).
6. Ghi bảng đối chiếu "dòng cũ → dòng mới" vào `NHAT-KY.md`.
