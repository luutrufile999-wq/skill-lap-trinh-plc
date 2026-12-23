# Bộ lập trình PLC cho Claude Code (tiếng Việt)

**Tải về → giải nén → mở thư mục bằng Claude Code → gõ `bắt đầu`.** Bộ tự kiểm tra máy, tự chạy thử công cụ, rồi dẫn bạn từng bước như làm việc với một **kỹ sư nhận viết chương trình PLC theo yêu cầu**. Bạn chỉ việc mô tả máy. AI sẽ:

1. **Hỏi khảo sát** từng nhóm câu như người đi xem máy, kèm gợi ý sẵn để bạn chỉ cần đồng ý, và **lập BẢN ĐẶC TẢ MÁY**: mô tả máy, nguyên tắc vận hành, thiết bị, chế độ, **lưu đồ chu trình (vẽ tự động)**, tình huống đặc biệt, an toàn, bảng lỗi, thông số, HMI, tiêu chí nghiệm thu. Điều gì AI tự đoán đều ghi thành câu hỏi và hỏi lại bạn. **Bạn duyệt bản đặc tả rồi AI mới viết code**, nên không hiểu nhầm ý.
2. **Cảnh báo an toàn** như người làm nghề: dừng khẩn đi dây cứng, không tự chạy lại sau mất điện, báo lỗi kẹt, khóa chéo, NPN/PNP, ngõ ra rơ-le hay transistor…
3. **Lập bảng I/O** theo đúng thiết bị, kèm trong bản đặc tả.
4. **Viết chương trình THEO bản đặc tả**, khung chia vùng rõ ràng, có ghi chú tiếng Việt. Kịch bản thử viết từ tiêu chí nghiệm thu bạn đã duyệt.
5. **Tự kiểm tra 3 lớp** cho tới khi sạch:
   - **soát lỗi**: cú pháp, toán hạng, địa chỉ ngoài vùng/ngoài model, cuộn dây kép, timer dùng trùng, lẫn 16/32 bit, lệnh thiếu sườn, đối chiếu bảng I/O, dừng khẩn;
   - **mô phỏng**: PLC ảo chạy theo vòng quét và chạy các kịch bản thử (chạy bình thường, dừng khẩn, kẹt cơ cấu, mất điện…);
   - **tự soát** theo checklist an toàn.
6. **Code đạt xong, AI hỏi bạn muốn làm tiếp gì** (chọn nhiều):
   - **Hồ sơ phần cứng**: sơ đồ đấu dây, hướng dẫn đấu từng chân (NPN/PNP, COM, diode, dừng khẩn cắt cứng), danh sách vật tư;
   - **Đưa code vào XDPPro** và cho XDPPro kiểm lại: hướng dẫn bạn từng bước, hoặc AI tự làm trên máy bạn nếu có quyền điều khiển máy tính (**thử nghiệm**). GX Works2: có bản lệnh và hướng dẫn, **cách dán chưa kiểm trên máy thật**. **AI không bao giờ nạp xuống PLC thật**;
   - **Màn HMI** Xinje TouchWin (thử nghiệm);
   - **Hướng dẫn vận hành** cho công nhân, in dán cạnh máy;
   - **Mô phỏng trực quan**:
     - **báo cáo trực quan** (một file `.html`, mở bằng trình duyệt, không cần mạng, gửi Zalo/email được): kết luận ĐẠT/KHÔNG ĐẠT, **biểu đồ thời gian** từng kịch bản (ngõ vào, ngõ ra, bước máy, timer, counter…), rê chuột xem giá trị từng lúc, chỗ sai tô đỏ;
     - **bảng điều khiển ảo** trên trình duyệt: bấm nút Start/Stop, đập dừng khẩn, gạt cảm biến, nhập thông số, xem đèn ngõ ra sáng, timer chạy, bước máy đổi theo thời gian thật; có nút **Mất điện**, chạy chậm / nhanh, chạy từng vòng quét, và **phát lại từng kịch bản thử như xem phim**. Chạy đúng PLC ảo đã dùng để kiểm.
7. **Bàn giao**: bản đặc tả đã duyệt, file chương trình, cách đưa vào phần mềm, checklist chạy thử, và các tài liệu bạn đã chọn ở bước 6.

Bạn vẫn là người **nạp chương trình và chạy thử trên máy thật**. Các ví dụ và chương trình trong bộ đã kiểm bằng PLC ảo, **chưa chạy trên máy thật**.

## Hỗ trợ ở bản 0.4

| PLC | Phần mềm | Mức |
|---|---|---|
| Xinje XD/XL (XD3-16T-E…) | XDPPro | A — đã đối chiếu manual chính hãng |
| Mitsubishi FX3U | GX Works2 | A |
| FX3U Trung Quốc loại KW3U/KK3U | GX Works2 / GX Developer | B — theo manual KW3U; loại khác xem manual đi kèm máy |
| HMI Xinje TS (TS2-700…) nối PLC Xinje | TouchWin Pro | thử nghiệm |

Dòng PLC khác sẽ có ở các bản sau. Skill sẽ nói rõ khi PLC chưa được hỗ trợ.

## Manual (tài liệu của hãng)

Repo **không chứa** manual nào của Xinje, Mitsubishi hay hãng khác. Khi bạn bắt đầu dùng, AI sẽ hỏi bạn chọn một trong hai cách:
- **Bạn tự gửi file manual**, hoặc
- **AI tìm và tải từ trang chính hãng** vào thư mục `tai-lieu-plc/` trên máy bạn. AI báo tên file, nguồn và dung lượng trước khi tải. Nếu không tải được (trang bắt đăng nhập…), AI đưa đường link để bạn tự tải.

Manual được chuyển sang chữ có đánh số trang, để AI tra đúng trang khi cần một con số.

## Cách dùng

**Cần có:**
- **Claude Code**: tab **Code** trong ứng dụng Claude trên máy tính, hoặc bản dòng lệnh `claude`.
- **Python 3.8 trở lên** (cài một lần). Windows: mở PowerShell gõ `winget install Python.Python.3.12`, hoặc tải ở python.org và nhớ tick **"Add python.exe to PATH"**. Chưa có Python thì lúc bắt đầu bộ sẽ nhắc.

**Các bước:**
1. Trên trang GitHub này bấm **Code → Download ZIP**.
2. Giải nén vào chỗ bạn muốn lưu dự án, ví dụ `D:\PLC\bo-lap-trinh-plc`. Có thể đổi tên thư mục tùy ý.
3. Mở thư mục đó bằng Claude Code:
   - Ứng dụng Claude: tab **Code** → chọn thư mục vừa giải nén → phiên mới.
   - Dòng lệnh: `cd D:\PLC\bo-lap-trinh-plc` rồi gõ `claude`.
   - Lần đầu Claude hỏi có tin thư mục này không: chọn **tin** (Trust), để bộ chạy được.
4. Gõ **`bắt đầu`** (hoặc `/bat-dau`).

Bộ sẽ tự:
- kiểm Python và công cụ đọc PDF;
- tạo thư mục `du-an/` và `tai-lieu-plc/`;
- **chạy thử bộ soát lỗi và PLC ảo** trên 2 chương trình mẫu, để chắc công cụ chạy đúng trên máy bạn;
- liệt kê các dự án đang làm dở và đang ở bước nào;
- đưa danh sách việc để bạn chọn: viết chương trình máy mới, chuyển FX3U ↔ Xinje, kiểm tra / sửa chương trình có sẵn, làm màn HMI, làm tiếp dự án, xem ví dụ mẫu, quản lý manual.

Mỗi máy có một thư mục hồ sơ `du-an/<ten-may>/`: bản đặc tả (có lưu đồ), bảng I/O, chương trình, kịch bản thử, nhật ký, đấu dây, hướng dẫn vận hành, biên bản bàn giao. Hôm sau mở lại và gõ `bắt đầu`, chọn "làm tiếp" là AI làm tiếp từ chỗ dừng.

## Cấu trúc thư mục

```
CLAUDE.md                 dặn việc cho AI (Claude tự đọc khi mở thư mục)
.claude/skills/
  bat-dau/                màn hình bắt đầu: tự kiểm + danh sách việc
  lap-trinh-plc/
    SKILL.md              quy trình và nguyên tắc của kỹ sư
    references/           kiến thức: quy trình, an toàn, mẫu mạch, từng dòng PLC, chuyển đổi, manual, HMI
    profiles/             hồ sơ PLC (vùng nhớ, model, lệnh, bẫy) cho bộ soát lỗi và mô phỏng
    scripts/              bat_dau.py, dac_ta.py, kiem_tra.py, mo_phong.py, bao_cao_html.py, bang_dieu_khien.py,
                          phan_cung.py, xuat_phan_mem.py, trang_html.py, tai_lieu.py, tao_hmi_touchwin.py;
                          giao_dien/ (trang báo cáo, bảng điều khiển)
    templates/            phiếu khảo sát, mẫu hồ sơ dự án
    examples/             ví dụ đủ quy trình (Xinje + FX3U)
du-an/                    hồ sơ các máy của bạn (tự tạo)
tai-lieu-plc/             manual của bạn (tự tạo, không bao giờ đưa lên mạng)
```

Thư mục `.claude` có thể bị ẩn trên một số máy, đó là bình thường. **Đừng xóa** nó: toàn bộ kiến thức và công cụ nằm trong đó.

## Cập nhật lên bản mới

Tải bản mới, giải nén, rồi chép **đè** `CLAUDE.md` và thư mục `.claude` sang thư mục cũ. `du-an/` và `tai-lieu-plc/` của bạn giữ nguyên.

## Thử công cụ không cần AI

```
python .claude/skills/lap-trinh-plc/scripts/bat_dau.py
```

Muốn tự xem thử giao diện trực quan trên ví dụ máy băng tải, không cần AI (chạy ở thư mục bộ):
```
python .claude/skills/lap-trinh-plc/scripts/bao_cao_html.py .claude/skills/lap-trinh-plc/examples/bang-tai-day-thung/chuong-trinh-xinje.txt --plc xinje-xd --model XD3-16T-E --io .claude/skills/lap-trinh-plc/examples/bang-tai-day-thung/io-xinje.csv --kb .claude/skills/lap-trinh-plc/examples/bang-tai-day-thung/kich-ban-xinje.kb --luu du-an/_vi-du/bang-tai-bao-cao.html
python .claude/skills/lap-trinh-plc/scripts/bang_dieu_khien.py .claude/skills/lap-trinh-plc/examples/bang-tai-day-thung/chuong-trinh-xinje.txt --plc xinje-xd --model XD3-16T-E --io .claude/skills/lap-trinh-plc/examples/bang-tai-day-thung/io-xinje.csv --kb .claude/skills/lap-trinh-plc/examples/bang-tai-day-thung/kich-ban-xinje.kb
```

## Lưu ý trách nhiệm

Chương trình PLC điều khiển máy thật, có thể gây nguy hiểm cho người. Skill giúp viết và tự kiểm tra, nhưng **không thay được** việc người có chuyên môn xem lại, đi dây an toàn đúng tiêu chuẩn và chạy thử có giám sát. Dùng theo giấy phép MIT, không có bảo đảm.

Góp ý, báo lỗi: mở **Issue** trên GitHub. Nhớ ghi model PLC, đoạn chương trình và hiện tượng.
