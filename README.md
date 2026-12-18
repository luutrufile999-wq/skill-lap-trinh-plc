# Skill lập trình PLC cho Claude Code (tiếng Việt)

Biến Claude thành một **kỹ sư nhận viết chương trình PLC theo yêu cầu**. Bạn chỉ việc mô tả máy. AI sẽ:

1. **Hỏi khảo sát** từng nhóm câu như người đi xem máy, kèm gợi ý sẵn để bạn chỉ cần đồng ý.
2. **Cảnh báo an toàn** như người làm nghề: dừng khẩn đi dây cứng, không tự chạy lại sau mất điện, báo lỗi kẹt, khóa chéo, NPN/PNP, ngõ ra rơ-le hay transistor…
3. **Lập bảng I/O và trình tự** để bạn duyệt **trước khi** viết code.
4. **Viết chương trình** theo khung chia vùng rõ ràng, có ghi chú tiếng Việt.
5. **Tự kiểm tra 3 lớp** cho tới khi sạch:
   - **soát lỗi**: cú pháp, toán hạng, địa chỉ ngoài vùng/ngoài model, cuộn dây kép, timer dùng trùng, lẫn 16/32 bit, lệnh thiếu sườn, đối chiếu bảng I/O, dừng khẩn;
   - **mô phỏng**: PLC ảo chạy theo vòng quét và chạy các kịch bản thử (chạy bình thường, dừng khẩn, kẹt cơ cấu, mất điện…);
   - **tự soát** theo checklist an toàn.
6. **Bàn giao**: file chương trình, cách đưa vào phần mềm, bảng đấu dây, checklist chạy thử.
7. **Làm màn HMI** Xinje TouchWin (thử nghiệm).

Bạn vẫn là người **nạp chương trình và chạy thử trên máy thật**.

## Hỗ trợ ở bản 0.1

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

## Cài đặt

Cần có **Claude Code** (bản CLI hoặc tab Code trong ứng dụng Claude trên máy tính) và **Python 3.8+**. Để đọc PDF cần thêm `pdftotext` (Poppler) hoặc `pypdf`: `python -m pip install pypdf`.

**Cách 1 — cài như plugin** (trong Claude Code, gõ lần lượt):
```
/plugin marketplace add luutrufile999-wq/skill-lap-trinh-plc
/plugin install lap-trinh-plc@skill-lap-trinh-plc
```

**Cách 2 — chép thư mục skill** (không cần lệnh plugin):
1. Tải repo về (nút **Code → Download ZIP** trên GitHub), giải nén.
2. Chép thư mục `plugins/lap-trinh-plc/skills/lap-trinh-plc` vào:
   - Windows: `C:\Users\<tên bạn>\.claude\skills\lap-trinh-plc`
   - macOS / Linux: `~/.claude/skills/lap-trinh-plc`
3. Mở lại Claude Code.

## Bắt đầu

Mở Claude Code trong một thư mục làm việc (ví dụ `D:\PLC\may-dong-goi`) và nói:

> Viết chương trình PLC cho máy dán nhãn, dùng Xinje XD3-24T-E, có màn TS2-700.

AI sẽ bắt đầu từ bước tiếp nhận. Mỗi máy có một thư mục hồ sơ (`du-an/<ten-may>/`) gồm yêu cầu, bảng I/O, trình tự, chương trình, kịch bản thử và nhật ký. Hôm sau mở lại, AI làm tiếp từ chỗ dừng.

## Thử công cụ không cần AI

```
cd plugins/lap-trinh-plc/skills/lap-trinh-plc/examples/bang-tai-day-thung
python ../../scripts/kiem_tra.py chuong-trinh-xinje.txt --plc xinje-xd --model XD3-16T-E --io io-xinje.csv
python ../../scripts/mo_phong.py chuong-trinh-xinje.txt --plc xinje-xd --kb kich-ban-xinje.kb
```

## Cấu trúc repo

```
.claude-plugin/marketplace.json
plugins/lap-trinh-plc/
  .claude-plugin/plugin.json
  skills/lap-trinh-plc/
    SKILL.md            quy trình và nguyên tắc (AI đọc đầu tiên)
    references/         kiến thức: quy trình, an toàn, mẫu mạch, từng dòng PLC, chuyển đổi, manual, HMI
    profiles/           hồ sơ PLC (vùng nhớ, model, lệnh, bẫy) cho bộ soát lỗi và mô phỏng
    scripts/            kiem_tra.py, mo_phong.py, tai_lieu.py, tao_hmi_touchwin.py
    templates/          phiếu khảo sát, mẫu hồ sơ dự án
    examples/           ví dụ đủ quy trình (Xinje + FX3U)
```

## Lưu ý trách nhiệm

Chương trình PLC điều khiển máy thật, có thể gây nguy hiểm cho người. Skill giúp viết và tự kiểm tra, nhưng **không thay được** việc người có chuyên môn xem lại, đi dây an toàn đúng tiêu chuẩn và chạy thử có giám sát. Dùng theo giấy phép MIT, không có bảo đảm.

Góp ý, báo lỗi: mở **Issue** trên GitHub. Nhớ ghi model PLC, đoạn chương trình và hiện tượng.
