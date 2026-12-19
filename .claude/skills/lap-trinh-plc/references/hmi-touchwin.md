# HMI XINJE TOUCHWIN PRO (dòng TS, ví dụ TS2-700-Z-B) — bản thử nghiệm

Bản này chỉ tạo màn cho **màn Xinje TS + PLC Xinje XD/XL**. Màn hãng khác hoặc PLC FX3U nối màn Xinje: chỉ giao **bản thiết kế màn** (bảng phần tử + địa chỉ) để khách tự vẽ.

## 1. Thiết kế trước, tạo file sau

Lập bảng cho khách duyệt (lưu `HMI.md` trong hồ sơ dự án):

| Trang | Phần tử | Chữ | Địa chỉ | Kiểu | Ghi chú |
|---|---|---|---|---|---|
| 1 Vận hành | Nút | CHẠY | M30 | nhấn (giữ ON khi bấm) | |
| 1 | Đèn | Băng chạy | Y0 | | xanh |
| 2 Cài đặt | Ô nhập | Thời gian đẩy | HD0 | 0,1–99,9 s | vùng giữ |

Quy tắc của người làm nghề:
- TS2-700: 800 × 480. Chữ ≥ 14, nút ≥ 120 × 50 cho ngón tay đeo găng.
- Mỗi trang: thanh tiêu đề, vùng nội dung, **thanh báo lỗi** (đọc mã lỗi D70), hàng nút chuyển trang ở dưới.
- Nút chạy/dừng từ HMI dùng kiểu **nhấn** (giữ thì ON, nhả OFF), PLC tự giữ bằng chương trình. Nút JOG phải kiểu nhấn.
- Nút nguy hiểm (xóa bộ đếm, nạp mặc định, reset encoder): bật **xác nhận** (`"xac_nhan": true`).
- Thông số nhập luôn ở vùng giữ (HD/HM) và có **giới hạn min/max**.
- **Dừng khẩn không đặt trên HMI** (chỉ nút thật). HMI chỉ hiện trạng thái.
- Mọi địa chỉ HMI phải có trong `io.csv` (loại `hmi` hoặc `tham_so`) để bộ soát lỗi không báo "đọc mà không ai ghi".

## 2. Tạo file .xjp

1. **File mẫu của khách** (làm một lần, skill không phát hành file mẫu): trong TouchWin Pro tạo project mới đúng model màn, chọn PLC Xinje XD, cài cổng; thêm đủ số trang; trên một trang đặt mỗi loại một điều khiển: Light key, Value input, Value display, Pilot lamp, Static text, Function key, Rectangle (+ Multistatus light nếu cần thanh báo lỗi). Chọn ảnh nút kiểu phẳng (Button/Flat) để đổi màu được. Lưu.
2. Kiểm file mẫu: `python <SKILL>/scripts/tao_hmi_touchwin.py --mau mau.xjp --xem`
3. Viết `hmi.json` theo cú pháp trong phần đầu `tao_hmi_touchwin.py` (`--help`).
4. Tạo: `python <SKILL>/scripts/tao_hmi_touchwin.py --mau mau.xjp --mo-ta hmi.json --ra may-xxx-HMI.xjp`
   (luôn ra file MỚI; trang nào không có trong mô tả thì giữ nguyên như file mẫu.)
5. Khách mở **bản sao** bằng TouchWin Pro (**không ghi đè project đang mở**), bấm Compile, chạy Simulation, bấm thử từng nút, nhập thử từng ô (nhập ngoài min/max phải bị chặn).

## 3. Những điều đã biết về TouchWin Pro

- Phần mềm chạy quyền **admin**; TouchWin tự lưu lại file .xjp khi mở/compile → luôn thử trên bản sao.
- Giới hạn nhập lưu theo đơn vị hiển thị; TouchWin tự quy đổi khi mở file (99,9 có thể hiện là 999 trong file — không phải lỗi).
- Mật khẩu nạp mặc định **123456**; muốn đọc ngược project từ màn về máy phải tích *Allow project upload* khi nạp (TS Software Manual tr.19, tr.133).
- Phân quyền: mỗi người dùng có một **cờ (Flag bit)**, đăng nhập đúng thì cờ ON; đưa cờ về OFF là đăng xuất. Bit nội bộ PSB 0–10000 dùng tự do (tr.51, tr.362). Bộ tạo màn bản này **chưa** tự cài mật khẩu/phân quyền: hướng dẫn khách cài trong *System settings → User Authority*.
- Ô số có tùy chọn đổi byte "High and low"; đổi thứ tự 2 word (số 32 bit) **chưa kiểm chứng** được.
- Số 32 bit trên PLC (HD20–HD21) → ô số đặt `"bit32": true`.

## 4. Giới hạn bản thử nghiệm

- Chưa kiểm bằng biên dịch tự động: **khách phải Compile và Simulation** trước khi nạp.
- Chỉ các phần tử: khung, chữ, nút, đèn, ô nhập, ô hiện số, phím chuyển trang, thanh báo lỗi.
- Không tạo trang mới: file mẫu phải có sẵn đủ số trang.
