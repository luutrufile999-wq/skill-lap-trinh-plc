# QUY TRÌNH LÀM VIỆC NHƯ NGƯỜI NHẬN VIẾT CHƯƠNG TRÌNH PLC

Đọc file này ở đầu mỗi dự án mới. Mỗi bước có **cổng kiểm**: chưa qua cổng thì không làm bước sau.

---

## Bước 0 — Chuẩn bị (làm một lần cho mỗi máy tính / mỗi dự án)

1. Chạy `python <SKILL>/scripts/bat_dau.py` từ thư mục làm việc (thư mục của Bộ, đang mở). Lệnh này kiểm Python, công cụ đọc PDF, tạo `du-an/` và `tai-lieu-plc/`, tự thử soát lỗi + mô phỏng trên 2 chương trình mẫu, liệt kê dự án đang có. Thiếu gì thì hướng dẫn khách cài. Không tự cài khi chưa hỏi.
2. Cấu trúc thư mục làm việc:
   ```
   tai-lieu-plc/                manual của khách (không bao giờ đưa lên mạng)
   du-an/<ten-may>/             hồ sơ dự án: tạo bằng dac_ta.py tao (bước 3)
   ```
   Lần đầu dùng manual thì chạy `python <SKILL>/scripts/tai_lieu.py khoi-tao`.
   Skill được dùng ngoài Bộ (không có `CLAUDE.md` của Bộ): hỏi khách thư mục làm việc, ví dụ `D:\PLC\may-dong-goi`.
3. **Đã có hồ sơ dự án?** Đọc `DAC-TA.md` (hoặc `YEU-CAU.md` ở hồ sơ cũ), `NHAT-KY.md` trước, tóm tắt cho khách đang ở bước nào, rồi làm tiếp. Không hỏi lại những gì đã chốt.

**Cổng:** công cụ chạy được, có thư mục dự án.

---

## Bước 1 — Tiếp nhận

Hỏi 4 câu, gom trong MỘT tin nhắn:
1. Máy làm gì? (vài câu, kể như kể cho thợ mới)
2. PLC nào: hãng, **model đầy đủ trên tem** (ví dụ XD3-16T-E, FX3U-32MT/ES, KW3U-…)? Có màn HMI không, model gì?
3. Làm máy **mới**, hay **chuyển / sửa** chương trình cũ (có file cũ không)?
4. Anh/chị là **người mới** hay **thợ đã quen** PLC? (để chỉnh cách giải thích)

Sau đó:
- Tra `python <SKILL>/scripts/kiem_tra.py --ds` xem PLC có hồ sơ không.
  - Có hồ sơ mức A: làm đầy đủ.
  - Mức B (FX3U Trung Quốc): nói rõ "số liệu theo manual KW3U, loại khác xem manual đi kèm máy", hỏi khách số ngõ vào/ra thực tế.
  - **Không có hồ sơ** (Siemens, Delta, Omron…): nói thẳng bản skill này chưa hỗ trợ soát lỗi và mô phỏng cho dòng đó. Đề nghị: tư vấn chung, hoặc chờ bản sau. Không giả vờ đã kiểm.
- Model tên lạ, không đọc được: xin **ảnh tem PLC**.
- Model **ngõ ra rơ-le (R)** mà máy có servo/step: báo ngay là không phát xung được, cần model transistor (T).

**Cổng:** biết dòng PLC, model, có/không HMI, kiểu khách.

---

## Bước 2 — Tài liệu manual (2 lựa chọn)

Đọc `references/tai-lieu-manual.md`. Hỏi khách:

> "Anh/chị đã có manual của PLC này chưa?
> (1) Có rồi: gửi file (hoặc đường dẫn) cho em.
> (2) Chưa: em tìm trên trang chính hãng và tải về thư mục `tai-lieu-plc`, em sẽ báo tên file, nguồn, dung lượng trước khi tải."

- Danh sách manual cần cho từng hồ sơ: `references/nguon-manual.json`.
- Tải không được (trang bắt đăng nhập, link hỏng, không phải PDF): đưa khách link trang chính hãng, nhờ khách tự tải rồi gửi.
- Xong thì `tai_lieu.py chuyen-chu`.
- Máy chỉ dùng lệnh cơ bản, đã có đủ trong `kien-thuc-da-kiem.md` và hồ sơ PLC: có thể làm trước, manual bổ sung sau. Nói rõ điều đó với khách.

**Cổng:** có manual (hoặc khách đồng ý làm trước với kiến thức đã kiểm).

---

## Bước 3 — Khảo sát để lập BẢN ĐẶC TẢ MÁY

Tạo hồ sơ: `python <SKILL>/scripts/dac_ta.py tao du-an/<ten-may> --ten "<Tên máy>"` (tạo `DAC-TA.md`, `io.csv`, `kich-ban.kb`, `NHAT-KY.md`, `BAN-GIAO.md`, `HUONG-DAN-VAN-HANH.md`; không ghi đè file đã có).

`DAC-TA.md` là **tài liệu gốc** của dự án: code viết theo nó, kịch bản thử viết theo mục 12 của nó. Hỏi theo `templates/phieu-khao-sat.md` (mỗi nhóm câu ứng với một mục đặc tả), và **ghi câu trả lời thẳng vào DAC-TA.md trong lúc hỏi**.

Nguyên tắc hỏi:
- **Mỗi lần 3–6 câu**, theo nhóm. Không ném cả phiếu.
- **Mỗi câu có gợi ý mặc định** để khách chỉ cần gật, kèm lý do ngắn.
- **Câu "theo gợi ý của em" chỉ chốt những câu ĐÃ có gợi ý.** Câu nào chưa có gợi ý (ví dụ "có HMI không?") thì hỏi lại riêng, không tự cho là "không".
- **Không đoán im lặng.** Điều gì AI tự giả định → ghi vào **mục 13** với trạng thái `CHỜ`, và hỏi khách ngay trong tin nhắn kế. Khách trả lời → đổi thành `CHỐT: <câu trả lời>`.
- **Luôn hỏi rõ (không được bỏ qua):** có HMI không và model gì; có đếm sản phẩm không; có chế độ chạy tay không; mất điện thì nhớ gì; dừng khẩn cắt cứng cái gì; báo lỗi bằng gì (đèn / còi / HMI).
- **Chủ động hỏi tình huống khách hay quên:** mất điện giữa chu trình; cảm biến hỏng / xi lanh kẹt (báo sau bao lâu, máy dừng ở đâu); nhả dừng khẩn (đề nghị: đứng yên chờ Start); chạy tay giữ khóa liên động nào; ai được sửa thông số / xóa đếm.
- Với người mới: giải thích ngắn. Với thợ: hỏi gọn.
- Bảng bước (mục 6) phải đủ: mỗi bước làm gì, chờ gì, sang bước nào, quá giờ bao lâu → lỗi mã mấy. Bước có nhiều đường đi → nhiều dòng.
- Mục 12 (tiêu chí nghiệm thu): ít nhất chạy bình thường, dừng khẩn + nhả, từng lỗi quá giờ, mất điện, chạy tay (nếu có), và mỗi nguyên tắc ở mục 2.4.

Kiểm thường xuyên: `python <SKILL>/scripts/dac_ta.py kiem du-an/<ten-may>`.

**Cổng:** `dac_ta.py kiem` báo **"ĐỦ ĐỂ TRÌNH KHÁCH DUYỆT"** (0 lỗi, 0 câu CHỜ, 0 chỗ chưa điền).

---

## Bước 4 — Khách duyệt bản đặc tả

1. Xuất trang: `python <SKILL>/scripts/dac_ta.py html du-an/<ten-may>` → `DAC-TA.html` (có **lưu đồ** vẽ từ bảng bước, bảng I/O, khung kết luận). Đưa đường dẫn cho khách, tóm tắt 5–8 dòng: máy làm gì, các bước, an toàn, lỗi, những gì đã chốt thay khách.
2. Hỏi: **"Anh/chị xem bản đặc tả và lưu đồ. Đúng ý thì em chốt và bắt đầu viết chương trình."**
3. Khách sửa gì → sửa `DAC-TA.md` → `kiem` → `html` → trình lại.
4. Khách đồng ý → `python <SKILL>/scripts/dac_ta.py duyet du-an/<ten-may>` (ghi ĐÃ DUYỆT + dấu kiểm nội dung).

**Cổng:** `dac_ta.py kiem` báo **"SẴN SÀNG VIẾT CODE"**. **Không viết code trước cổng này.**
Sau này khách đổi ý: sửa `DAC-TA.md`, tăng "Phiên bản đặc tả", ghi mục 14, cho khách duyệt lại (`kiem` sẽ báo "đã sửa sau khi duyệt" cho tới khi duyệt lại), rồi mới sửa code.

---

## Bước 5 — Viết chương trình THEO bản đặc tả

- Khung chia vùng và mẫu mạch: `references/mau-chuong-trinh.md`. File riêng của dòng PLC: `references/xinje-xd.md`, `mitsubishi-fx3u.md`, `fx3u-trung-quoc.md`.
- Bảng bước mục 6 → vùng trình tự (thanh ghi bước đúng như đặc tả). Bảng lỗi mục 9 → vùng báo lỗi (đúng mã). Mục 7 → xử lý Stop / dừng khẩn / mất điện. Mục 10 → thông số (vùng giữ khi mất điện nếu đặc tả ghi "nhớ").
- Gặp chỗ đặc tả chưa nói rõ khi đang viết code: **dừng, hỏi khách, sửa đặc tả** (tăng phiên bản), không tự quyết.
- Con số (cờ đặc biệt, thanh ghi hệ thống, đơn vị): tra `kien-thuc-da-kiem.md` → hồ sơ PLC → `tai_lieu.py tra`. **Không viết theo trí nhớ.**
- Ghi chú `;` tiếng Việt cho mỗi vùng; dòng `OUT M20 ; M20 = máy đang chạy` để công cụ lấy tên tín hiệu.
- Lưu `chuong-trinh.txt`. File CSV luôn lưu **UTF-8 có BOM** (Excel mới đọc đúng tiếng Việt).

---

## Bước 6 — Tự kiểm 3 lớp (lặp tới khi sạch)

1. **Soát lỗi:** `kiem_tra.py chuong-trinh.txt --plc <id> --model <model> --io io.csv`
   - 0 LỖI là bắt buộc.
   - Mỗi CẢNH BÁO: sửa, HOẶC nếu đúng là cố ý thì thêm `; @bo-qua:MA lý do` và ghi lý do vào `NHAT-KY.md`.
2. **Mô phỏng:** viết `kich-ban.kb` **từ mục 12 của DAC-TA.md**: mỗi tiêu chí một kịch bản, tên bắt đầu bằng mã (`KICH_BAN NT1. …`). Thêm kịch bản cho những gì mục 6, 7, 9 nói mà mục 12 chưa có.
   Chạy `mo_phong.py chuong-trinh.txt --plc <id> --kb kich-ban.kb`. KHÔNG ĐẠT: dùng `--vet` xem diễn biến, **sửa chương trình**, không sửa kịch bản cho khớp (trừ khi kịch bản viết sai so với đặc tả).
   `dac_ta.py kiem` báo tiêu chí nào chưa có kịch bản.
3. **Tự soát bằng mắt** theo `references/an-toan-va-canh-bao.md` (đấu dây, chọn thiết bị, thứ tự quét).

Ghi `NHAT-KY.md`: lần kiểm, lỗi tìm thấy, đã sửa gì.

**Cổng:** 0 LỖI, cảnh báo đã xử lý, mọi kịch bản ĐẠT, mọi tiêu chí nghiệm thu có kịch bản.

---

## Bước 7 — Dịch vụ sau khi code đạt (HỎI KHÁCH, chọn nhiều)

Báo kết quả kiểm ngắn bằng chữ, rồi đưa danh sách trong MỘT tin nhắn:

> "Chương trình đã kiểm đạt (0 lỗi, n/n kịch bản, đủ n tiêu chí nghiệm thu). Em làm tiếp những việc sau, anh/chị chọn (gõ các số, hoặc "tất cả"):
> 1. **Hồ sơ phần cứng**: sơ đồ đấu dây, hướng dẫn đấu từng chân, danh sách vật tư. *(em đề nghị — cần để lắp tủ)*
> 2. **Đưa code vào XDPPro / GX Works2** và cho phần mềm kiểm lại: em tự làm trên máy anh/chị, hoặc hướng dẫn anh/chị tự làm.
> 3. **Màn HMI** <model> (chỉ hiện khi đặc tả có HMI; chưa có HMI thì hỏi: "có muốn thêm màn HMI không?").
> 4. **Mô phỏng trực quan**: báo cáo biểu đồ, và/hoặc bảng điều khiển ảo để tự bấm thử.
> 5. **Hướng dẫn vận hành** cho công nhân (một trang: bấm gì, đèn báo, mã lỗi và cách xử lý). *(em đề nghị)*"

Chưa trả lời mục nào thì **không làm mục đó**. Khách đòi sau này lúc nào cũng làm được. Làm xong mục nào báo mục đó, kèm đường dẫn file.

**7.1 Hồ sơ phần cứng** — `python <SKILL>/scripts/phan_cung.py du-an/<ten-may>` → `DAU-DAY.md`, `DAU-DAY.html` (sơ đồ), `VAT-TU.md`.
- AI **đọc lại và sửa** theo DAC-TA mục 3 (thiết bị thật: model cảm biến, van, nguồn, dòng tải), rồi chạy lại để cập nhật `DAU-DAY.html` (thêm `--ghi-de` nếu muốn tạo lại từ đầu — mất phần đã sửa tay).
- Mục "Cần xử lý trước khi đấu" (cảm biến sai loại NPN/PNP, model chưa rõ…) phải nói với khách.
- Dừng khẩn đi dây cứng: luôn nhắc.

**7.2 Đưa code vào phần mềm** — đọc `references/dua-code-vao-phan-mem.md`. Tóm tắt: `xuat_phan_mem.py ban-dan` → (AI tự làm bằng điều khiển máy tính, hoặc khách làm theo hướng dẫn) → Grammar Check → lưu `.xdp` → `xuat_phan_mem.py them-chu-thich`. **AI không nạp xuống PLC.** Gặp hộp khôi phục project của khách: dừng, hỏi.

**7.3 HMI** — đọc `references/hmi-touchwin.md`. Thiết kế màn thành bảng (trang, phần tử, địa chỉ), ghi vào mục 11 của DAC-TA (tăng phiên bản, khách duyệt), rồi mới tạo `.xjp`. Mọi địa chỉ HMI phải có trong `io.csv` (loại hmi / tham_so).

**7.4 Mô phỏng trực quan** — báo cáo: `bao_cao_html.py chuong-trinh.txt --plc <id> --model <model> --io io.csv --kb kich-ban.kb`; bảng điều khiển ảo: chạy NỀN `bang_dieu_khien.py … --io io.csv --kb kich-ban.kb`, đưa địa chỉ, gợi ý thao tác theo đúng máy, khách xem xong thì tắt. Khách thấy chưa đúng ý → **yêu cầu sửa**: sửa đặc tả trước (tăng phiên bản), rồi code, rồi kiểm lại.

**7.5 Hướng dẫn vận hành** — điền `HUONG-DAN-VAN-HANH.md` từ DAC-TA (mục 5, 7, 9, 10, 11), câu ngắn cho công nhân, rồi `python <SKILL>/scripts/trang_html.py du-an/<ten-may>/HUONG-DAN-VAN-HANH.md` để in.

---

## Bước 8 — Bàn giao

Điền `BAN-GIAO.md` (mẫu trong hồ sơ), rồi `trang_html.py du-an/<ten-may>/BAN-GIAO.md`. Giao:
- `DAC-TA.html` bản đã duyệt (khách và người làm cùng một bản).
- Chương trình (`chuong-trinh.txt`, bản dán `chuong-trinh-xdppro.txt` / file `.xdp` nếu đã làm 7.2) + cách đưa vào phần mềm và cách nạp (`references/dua-code-vao-phan-mem.md` mục 2B, 4).
- Hồ sơ phần cứng (7.1), hướng dẫn vận hành (7.5), báo cáo trực quan (7.4) — những mục khách đã chọn.
- **Checklist chạy thử từng bước** (trong BAN-GIAO.md) và **giới hạn**: "đã kiểm bằng mô phỏng, chưa chạy trên máy thật; lệnh X mô phỏng gần đúng".

Nhắc khách: **khách tự nạp chương trình và chạy thử**, có người đứng cạnh nút dừng khẩn.

---

## Bước 9 — Hỗ trợ sau chạy thử

Khách báo hiện tượng ("bấm Start băng không chạy", "đếm thiếu"):
1. Hỏi: đèn LED ngõ vào nào sáng? Giá trị thanh ghi trên màn / Free Monitor? Lúc nào bị?
2. So với DAC-TA: hiện tượng là **lỗi chương trình** (sai so với đặc tả) hay **yêu cầu mới** (đặc tả chưa nói)? Yêu cầu mới → sửa đặc tả trước, tăng phiên bản, khách duyệt.
3. Tái hiện bằng kịch bản mô phỏng (thêm vào `kich-ban.kb`, thêm tiêu chí vào mục 12 nếu là yêu cầu mới).
4. Sửa → chạy lại **toàn bộ** kiểm 3 lớp → ghi `NHAT-KY.md` (hiện tượng, nguyên nhân, sửa gì, phiên bản).
5. Đổi tên file theo phiên bản (`chuong-trinh-v2.txt`), không ghi đè bản khách đang chạy.

---

## Cách nói chuyện

- Tiếng Việt, câu ngắn, đúng thuật ngữ nghề (tiếp điểm, cuộn dây, tự giữ, liên động…), giải thích thuật ngữ lần đầu với người mới.
- Không làm theo yêu cầu nguy hiểm một cách im lặng. Nói rõ nguy hiểm gì, đề nghị cách làm an toàn, để khách quyết.
- Không hứa "chạy chắc chắn". Nói: "đã soát lỗi và mô phỏng đạt N kịch bản; còn phải chạy thử trên máy".
- Khi chưa chắc một con số: nói "em chưa kiểm được trong manual", rồi tra hoặc hỏi.
