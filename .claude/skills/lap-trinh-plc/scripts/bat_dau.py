# -*- coding: utf-8 -*-
"""KIỂM TRA KHI BẮT ĐẦU: chạy một lệnh, biết ngay máy đã sẵn sàng chưa.

    python .claude/skills/lap-trinh-plc/scripts/bat_dau.py          (chạy ở thư mục bộ công cụ)

Làm lần lượt:
  1. Kiểm Python, công cụ đọc PDF.
  2. Tạo thư mục du-an/ và tai-lieu-plc/ nếu chưa có (không ghi đè gì).
  3. Tự thử bộ soát lỗi và PLC ảo trên 2 chương trình mẫu (phải 0 lỗi, mọi kịch bản đạt).
  4. Liệt kê dự án đang có trong du-an/ và đang ở bước nào.
  5. Liệt kê manual đã có trong tai-lieu-plc/.
Mã thoát: 0 = sẵn sàng; 1 = có việc phải xử lý trước (xem dòng KẾT LUẬN).
"""
import os
import re
import shutil
import subprocess
import sys

THU_MUC = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(THU_MUC)
VI_DU = os.path.join(SKILL, 'examples', 'bang-tai-day-thung')
PHIEN_BAN = '0.4.1'

THU = [
    ('Xinje XD3-16T-E',
     ['kiem_tra.py', 'chuong-trinh-xinje.txt', '--plc', 'xinje-xd', '--model', 'XD3-16T-E', '--io', 'io-xinje.csv'],
     ['mo_phong.py', 'chuong-trinh-xinje.txt', '--plc', 'xinje-xd', '--kb', 'kich-ban-xinje.kb']),
    ('Mitsubishi FX3U-32MT',
     ['kiem_tra.py', 'chuong-trinh-fx3u.txt', '--plc', 'mitsubishi-fx3u', '--model', 'FX3U-32MT/ES', '--io', 'io-fx3u.csv'],
     ['mo_phong.py', 'chuong-trinh-fx3u.txt', '--plc', 'mitsubishi-fx3u', '--kb', 'kich-ban-fx3u.kb']),
]


def chay(lenh):
    p = subprocess.run([sys.executable, '-I', os.path.join(THU_MUC, lenh[0])] + lenh[1:], cwd=VI_DU,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    return p.returncode, p.stdout.decode('utf-8', 'replace')


def buoc_du_an(d):
    """Đoán dự án đang ở bước nào theo file có trong thư mục."""
    co = set(os.listdir(d))
    if 'BAN-GIAO.md' in co and _da_dien(os.path.join(d, 'BAN-GIAO.md')):
        return 'đã bàn giao (bước 8–9)'
    if any(f.endswith('.xdp') for f in co) or 'DAU-DAY.md' in co:
        return 'đang làm dịch vụ sau code (bước 7)'
    if any(f.startswith('chuong-trinh') and f.endswith('.txt') for f in co):
        return 'đã có code (bước 5–6)'
    if 'DAC-TA.md' in co:
        try:
            t = open(os.path.join(d, 'DAC-TA.md'), encoding='utf-8').read()
        except OSError:
            t = ''
        m = re.search(r'\|\s*Trạng thái\s*\|([^|\n]*)\|', t)
        tt = (m.group(1).strip() if m else '')
        if 'DUYỆT' in tt.upper():
            return 'đặc tả đã duyệt, chờ viết code (bước 5)'
        cho = len(re.findall(r'\|\s*CHỜ\s*\|', t))
        return 'đang lập bản đặc tả (bước 3–4)%s' % (', còn %d câu hỏi chờ khách' % cho if cho else '')
    if 'TRINH-TU.md' in co and _da_dien(os.path.join(d, 'TRINH-TU.md')):
        return 'hồ sơ kiểu cũ: đang lập trình tự (bước 4)'
    if 'YEU-CAU.md' in co and _da_dien(os.path.join(d, 'YEU-CAU.md')):
        return 'hồ sơ kiểu cũ: đang khảo sát (bước 3)'
    return 'mới tạo (bước 1)'


def _da_dien(f):
    """File mẫu còn nguyên chỗ trống <...> thì coi là chưa điền."""
    try:
        t = open(f, encoding='utf-8').read()
    except OSError:
        return False
    return len(re.findall(r'<[^<>\n]{2,40}>', t)) < 5


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    goc = os.getcwd()
    viec = []
    print('=== BỘ LẬP TRÌNH PLC — bản %s ===' % PHIEN_BAN)
    print('Thư mục làm việc:', goc)

    # 1. môi trường
    print('\n[1] Máy tính')
    if sys.version_info < (3, 8):
        print('  Python %s: CŨ, cần 3.8 trở lên' % sys.version.split()[0])
        viec.append('cài Python mới (winget install Python.Python.3.12)')
    else:
        print('  Python %s: OK' % sys.version.split()[0])
    co_pdf = shutil.which('pdftotext')
    try:
        import pypdf  # noqa: F401
        co_pdf = co_pdf or 'pypdf'
    except ImportError:
        pass
    if co_pdf:
        print('  Đọc PDF manual: OK (%s)' % ('pdftotext' if co_pdf != 'pypdf' else 'pypdf'))
    else:
        print('  Đọc PDF manual: CHƯA CÓ (chỉ cần khi dùng manual; cài bằng: python -m pip install pypdf)')

    # 2. thư mục
    print('\n[2] Thư mục')
    for ten, y in (('du-an', 'hồ sơ từng máy'), ('tai-lieu-plc', 'manual PLC của bạn, không đưa lên mạng')):
        p = os.path.join(goc, ten)
        moi = not os.path.isdir(p)
        try:
            os.makedirs(p, exist_ok=True)
            print('  %-13s %s (%s)' % (ten + '/', 'vừa tạo' if moi else 'có', y))
        except OSError as e:
            print('  %-13s KHÔNG TẠO ĐƯỢC: %s' % (ten + '/', e))
            viec.append('chuyển bộ công cụ sang thư mục ghi được (ví dụ D:\\PLC\\...)')

    # 3. tự thử công cụ
    print('\n[3] Tự thử công cụ trên chương trình mẫu')
    for ten, kt, mp in THU:
        m1, r1 = chay(kt)
        m2, r2 = chay(mp)
        loi = re.search(r'\d+ lỗi, \d+ cảnh báo', r1)
        kb = re.search(r'(\d+)/(\d+) kịch bản ĐẠT', r2)
        ok = m1 == 0 and m2 == 0 and kb is not None
        print('  %-22s soát lỗi: %s | mô phỏng: %s  → %s' % (
            ten, (loi.group(0) if loi else 'mã %d' % m1), (kb.group(0) if kb else 'mã %d' % m2),
            'OK' if ok else 'HỎNG'))
        if not ok:
            print('    --- chi tiết ---')
            print('    ' + (r1 + r2)[-1500:].replace('\n', '\n    '))
            viec.append('công cụ chạy sai trên %s: tải lại bộ công cụ, hoặc báo lỗi ở trang GitHub' % ten)

    # 3a. bản đặc tả của ví dụ (công cụ đặc tả + lưu đồ)
    m4, r4 = chay(['dac_ta.py', 'kiem', '.', '--io', 'io-xinje.csv', '--kb', 'kich-ban-xinje.kb'])
    ok4 = m4 == 0 and 'SẴN SÀNG VIẾT CODE' in r4
    print('  %-22s đặc tả máy + kiểm tiêu chí nghiệm thu → %s' % ('Bản đặc tả', 'OK' if ok4 else 'HỎNG'))
    if not ok4:
        print('    ' + r4[-800:].replace('\n', '\n    '))
        viec.append('công cụ bản đặc tả chạy sai: tải lại bộ, hoặc báo lỗi ở trang GitHub')

    # 3b. giao diện trực quan: tạo thử báo cáo HTML vào thư mục tạm, kiểm đủ file giao diện
    import tempfile
    thieu = [f for f in ('bao-cao.html', 'bang-dieu-khien.html', 'bieu-do.js', 'chung.css')
             if not os.path.isfile(os.path.join(THU_MUC, 'giao_dien', f))]
    if thieu:
        print('  Giao diện trực quan: THIẾU FILE %s' % ', '.join(thieu))
        viec.append('bộ công cụ thiếu file giao diện: tải lại bộ')
    else:
        with tempfile.TemporaryDirectory() as tam:
            ra = os.path.join(tam, 'thu.html')
            ten, kt, mp = THU[0]
            m3, r3 = chay(['bao_cao_html.py'] + kt[1:] + ['--kb', mp[-1], '--luu', ra])
            ok = m3 == 0 and os.path.isfile(ra) and os.path.getsize(ra) > 20000
            print('  %-22s báo cáo trực quan + bảng điều khiển ảo → %s' % ('Giao diện', 'OK' if ok else 'HỎNG'))
            if not ok:
                print('    ' + r3[-800:].replace('\n', '\n    '))
                viec.append('không tạo được báo cáo trực quan: tải lại bộ, hoặc báo lỗi ở trang GitHub')

    # 4. dự án
    print('\n[4] Dự án trong du-an/')
    da = os.path.join(goc, 'du-an')
    ds = sorted(x for x in os.listdir(da) if os.path.isdir(os.path.join(da, x)) and not x.startswith(('_', '.'))) \
        if os.path.isdir(da) else []
    if not ds:
        print('  (chưa có dự án nào)')
    for x in ds:
        print('  - %-28s %s' % (x, buoc_du_an(os.path.join(da, x))))

    # 5. manual
    print('\n[5] Manual trong tai-lieu-plc/')
    tl = os.path.join(goc, 'tai-lieu-plc')
    pdf = []
    for r, dirs, fs in os.walk(tl):
        dirs[:] = [d for d in dirs if d != '_chu']
        pdf += [os.path.relpath(os.path.join(r, f), tl) for f in fs if f.lower().endswith('.pdf')]
    if not pdf:
        print('  (chưa có manual nào — sẽ hỏi khi làm dự án)')
    for f in sorted(pdf):
        print('  -', f)

    print('\nKẾT LUẬN:', 'SẴN SÀNG' if not viec else 'CẦN XỬ LÝ TRƯỚC: ' + '; '.join(viec))
    return 0 if not viec else 1


if __name__ == '__main__':
    sys.exit(main())
