# HƯỚNG DẪN ĐẤU DÂY — Máy băng tải đẩy sản phẩm vào thùng

> PLC: **XD3-16T-E (bản thứ hai: Mitsubishi FX3U-32MT/ES)** · Ngõ vào: **NPN (sink)** · Ngõ ra: **transistor NPN (tải nối +24V → tải → Y)**
> **Luôn ngắt điện khi đấu dây.** Thứ tự chân thật: đối chiếu **nhãn in trên PLC**.
> Số liệu theo: XD-HW tr.97, tr.126, tr.130, tr.131 (xem references/kien-thuc-da-kiem.md).

## 1. Nguồn

- PLC đuôi **-E** dùng nguồn **220 VAC**: đấu qua **CB 2 cực**, nối dây đất vào chân **FG** và vỏ tủ.
- Chân **24V / 0V trên PLC là nguồn RA cho cảm biến**, tối đa **200 mA**. **Không** nối nguồn 24 V bên ngoài vào hai chân này.
  - Máy này có 3 cảm biến: cộng dòng tiêu thụ ghi trên tem từng cảm biến, phải nhỏ hơn 200 mA.
- Ngõ ra (van, đèn, rơ-le…) dùng **bộ nguồn 24 VDC riêng**. Dòng nguồn ≥ tổng dòng các tải bật cùng lúc, cộng thêm khoảng 30 % dự phòng.
- Có màn HMI 24 VDC thì cấp từ bộ nguồn riêng này, không lấy từ chân 24V của PLC.

## 2. Sơ đồ đấu dây

<!-- chen:so-do -->

## 3. Ngõ vào

- PLC ngõ vào NPN: chân **COM của hàng ngõ vào → 0V**. Tiếp điểm nối giữa chân X và COM.

| Chân | Thiết bị | Loại | Cách nối |
|---|---|---|---|
| **X0** | Nút Start (cũng là xác nhận đã thay thùng) | nút / công tắc / tiếp điểm | Một đầu → chân X, đầu kia → COM ngõ vào (thường hở NO) |
| **X1** | Nút Stop / Reset lỗi | nút / công tắc / tiếp điểm | Một đầu → chân X, đầu kia → COM ngõ vào (thường hở NO) |
| **X2** | Dừng khẩn | nút / công tắc / tiếp điểm, NC | Một đầu → chân X, đầu kia → COM ngõ vào (tiếp điểm thường đóng NC) |
| **X4** | Cảm biến có sản phẩm | cảm biến NPN 3 dây | Nâu → +24V · Xanh dương → 0V · **Đen → chân X** |
| **X5** | Xi lanh ở gốc | cảm biến NPN 3 dây | Nâu → +24V · Xanh dương → 0V · **Đen → chân X** |
| **X6** | Xi lanh tới cuối | cảm biến NPN 3 dây | Nâu → +24V · Xanh dương → 0V · **Đen → chân X** |
| **X7** | Rơ-le nhiệt motor | nút / công tắc / tiếp điểm, NC | Một đầu → chân X, đầu kia → COM ngõ vào (tiếp điểm thường đóng NC) |

## 4. Ngõ ra

- Ngõ ra transistor: **5–30 VDC**, 0,3 A/điểm, 0,5 A cho mỗi 4 điểm. **Không đóng cắt được 220 VAC** → dùng rơ-le trung gian.
- Tải cảm DC (cuộn van, cuộn rơ-le): **diode song song cuộn** (chịu áp ngược 5–10 lần áp tải). Tải cảm AC: **mạch RC** (≈ 0,1 µF + 100–200 Ω). (XD-HW tr.130)

| Chân | Thiết bị | Loại | Cách nối |
|---|---|---|---|
| **Y0** | Motor băng tải | contactor / motor | +24V (nguồn ngoài) → cuộn rơ-le trung gian 24 VDC (có diode) → chân Y; chân COM của nhóm → 0V; tiếp điểm rơ-le đóng cuộn contactor |
| **Y1** | Van xi lanh đẩy | cuộn van | +24V (nguồn ngoài) → cuộn van 24 VDC → chân Y; chân COM của nhóm → 0V. **Diode 1N4007 song song cuộn**, vạch (cathode) về phía +24V |
| **Y2** | Đèn xanh (đang chạy) | đèn báo | +24V (nguồn ngoài) → đèn / còi 24 VDC → chân Y; chân COM của nhóm → 0V |
| **Y3** | Đèn đỏ (lỗi) | đèn báo | +24V (nguồn ngoài) → đèn / còi 24 VDC → chân Y; chân COM của nhóm → 0V |
| **Y4** | Còi | còi | +24V (nguồn ngoài) → đèn / còi 24 VDC → chân Y; chân COM của nhóm → 0V |

## 5. Dừng khẩn — đi dây cứng

- Nút dừng khẩn phải **cắt trực tiếp nguồn của cơ cấu nguy hiểm** (dây +24V cấp cho van / cuộn contactor), không chỉ báo cho PLC.
- Dùng nút nấm có **2 tiếp điểm NC**: một tiếp điểm cắt nguồn cơ cấu, một tiếp điểm đưa về PLC (X2) để PLC biết và báo lỗi.
- Nhả dừng khẩn: máy phải đứng yên, chờ Reset và Start (chương trình đã làm, xem DAC-TA.md mục 7).

## 6. Kiểm tra sau khi đấu (chưa cấp khí / động lực)

1. [ ] Chưa cấp điện: đo thông mạch theo bảng trên, không chạm chập +24V với 0V.
2. [ ] Cấp điện PLC: tác động từng nút / cảm biến → **đèn LED ngõ vào đúng chân** sáng.
3. [ ] Dừng khẩn: nhấn → đèn LED ngõ vào dừng khẩn **tắt** (NC).
4. [ ] Ép từng ngõ ra (XDPPro: Free Monitor; GX Works2: Device test) → đúng cơ cấu tác động.
5. [ ] Đo nguồn 24 V khi mọi tải bật: không sụt quá 10 %.

## 7. Ghi chú

- Bản này tạo tự động từ `io.csv` và model PLC. AI đã đọc lại và sửa theo thiết bị thật của khách trước khi giao.
- Mục nào ghi **CHƯA CHẮC**: đối chiếu manual / nhãn thiết bị trước khi đấu.
