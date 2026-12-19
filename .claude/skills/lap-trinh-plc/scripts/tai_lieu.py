# -*- coding: utf-8 -*-
"""QUẢN LÝ TÀI LIỆU MANUAL trên máy người dùng: kiểm môi trường, tạo thư mục, tải manual
(chỉ từ nguồn chính hãng), chuyển PDF sang chữ có đánh số trang, tra cứu nhanh.

Thư mục tài liệu (mặc định ./tai-lieu-plc, đổi bằng --goc):
    tai-lieu-plc/
      <ho-so>/            PDF manual, ví dụ xinje-xd/XDXL_Instruction_Manual.pdf
      _chu/<ho-so>/       bản chữ, mỗi trang mở đầu bằng "==== TRANG N ===="
      MUC-LUC.md          danh sách manual: tên, nguồn, ngày tải, số trang
      KIEN-THUC-DA-KIEM.md  sổ các con số đã đối chiếu manual (tra ở đây TRƯỚC)

Lệnh:
    python tai_lieu.py moi-truong                       kiểm Python, pdftotext, quyền ghi
    python tai_lieu.py khoi-tao                         tạo thư mục + sổ kiến thức ban đầu
    python tai_lieu.py tai <url> --ho-so xinje-xd [--ten file.pdf] [--cho-phep-mien ten-mien]
    python tai_lieu.py them <file.pdf> --ho-so xinje-xd   chép PDF người dùng đưa vào thư mục
    python tai_lieu.py chuyen-chu                       chuyển mọi PDF mới sang chữ
    python tai_lieu.py tra D8348                        tìm trong mọi manual
    python tai_lieu.py tra "receive timeout" -f Instruction -c 2
    python tai_lieu.py tra "Y1000[0-3]" -r -w
    python tai_lieu.py trang Positioning 87 88          đọc đúng trang 87–88 của file có tên chứa "Positioning"
    python tai_lieu.py muc-luc                          in danh sách manual đã có
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

THU_MUC = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(THU_MUC)
NGUON = os.path.join(SKILL, 'references', 'nguon-manual.json')
KIEN_THUC_GOC = os.path.join(SKILL, 'references', 'kien-thuc-da-kiem.md')
TRANG = re.compile(r'^==== TRANG (\d+) ====$')
GIOI_HAN_MB = 300


def goc(a):
    return os.path.abspath(a.goc or 'tai-lieu-plc')


# ---------------------------------------------------------------- môi trường
def moi_truong(a):
    ok = True
    print('Python:', sys.version.split()[0], '(cần 3.8 trở lên)' if sys.version_info < (3, 8) else 'OK')
    if sys.version_info < (3, 8):
        ok = False
    p = shutil.which('pdftotext')
    print('pdftotext:', p or 'KHÔNG CÓ')
    try:
        import pypdf  # noqa: F401
        print('pypdf: có (dùng khi không có pdftotext)')
        co_pypdf = True
    except ImportError:
        co_pypdf = False
        print('pypdf: không có')
    if not p and not co_pypdf:
        ok = False
        print('  → Cần MỘT trong hai để đọc PDF:')
        print('    - Cài pypdf:  python -m pip install pypdf')
        print('    - Hoặc cài Poppler (có pdftotext). Windows: winget install oschwartz10612.Poppler, rồi mở lại cửa sổ lệnh.')
    if os.name == 'nt':
        print('PowerShell (OCR ảnh scan, xuất ảnh trang): có sẵn trên Windows 10/11')
    else:
        print('OCR ảnh scan: cần cài tesseract (ngoài Windows).')
    g = goc(a)
    try:
        os.makedirs(g, exist_ok=True)
        f = os.path.join(g, '.thu-ghi')
        open(f, 'w').close()
        os.remove(f)
        print('Thư mục tài liệu:', g, '(ghi được)')
    except OSError as e:
        ok = False
        print('Thư mục tài liệu:', g, 'KHÔNG GHI ĐƯỢC:', e)
    print('KẾT LUẬN:', 'đủ để chạy' if ok else 'còn thiếu, xem ở trên')
    return 0 if ok else 1


def khoi_tao(a):
    g = goc(a)
    os.makedirs(os.path.join(g, '_chu'), exist_ok=True)
    kt = os.path.join(g, 'KIEN-THUC-DA-KIEM.md')
    if not os.path.exists(kt) and os.path.exists(KIEN_THUC_GOC):
        shutil.copy(KIEN_THUC_GOC, kt)
        print('Tạo', kt, '(bản đầu từ skill; mỗi lần kiểm chứng thêm con số thì ghi vào đây)')
    ml = os.path.join(g, 'MUC-LUC.md')
    if not os.path.exists(ml):
        with open(ml, 'w', encoding='utf-8') as f:
            f.write('# MỤC LỤC MANUAL\n\n| Hồ sơ | File | Số trang | Nguồn | Ngày |\n|---|---|---|---|---|\n')
        print('Tạo', ml)
    print('Thư mục tài liệu:', g)
    return 0


# ---------------------------------------------------------------- tải
def _mien(url):
    return (urllib.parse.urlparse(url).hostname or '').lower()


def _khop(host, mien):
    return host == mien or host.endswith('.' + mien)


def tai(a):
    with open(NGUON, encoding='utf-8') as f:
        ng = json.load(f)
    url = a.url
    if not url.lower().startswith('https://') and not url.lower().startswith('http://'):
        raise SystemExit('Link phải bắt đầu bằng https://')
    host = _mien(url)
    for m in ng['mien_chan']:
        if _khop(host, m):
            raise SystemExit('Từ chối: %s là trang chia sẻ lại, không phải nguồn chính hãng. '
                             'Tìm trên trang của hãng, hoặc nhờ người dùng tự tải rồi dùng lệnh "them".' % host)
    hop_le = [m for ms in ng['mien_chinh_hang'].values() for m in ms] + (a.cho_phep_mien or [])
    if not any(_khop(host, m) for m in hop_le):
        raise SystemExit('Từ chối: %s không nằm trong danh sách tên miền chính hãng. Hỏi người dùng; nếu họ đồng ý '
                         'thì chạy lại với --cho-phep-mien %s' % (host, host))
    thu_muc = os.path.join(goc(a), a.ho_so)
    os.makedirs(thu_muc, exist_ok=True)
    ten = a.ten or os.path.basename(urllib.parse.urlparse(url).path) or 'manual.pdf'
    ten = re.sub(r'[^\w.\-]+', '_', urllib.parse.unquote(ten))
    if not ten.lower().endswith('.pdf'):
        ten += '.pdf'
    dich = os.path.join(thu_muc, ten)
    if os.path.exists(dich):
        print('Đã có:', dich)
        return 0
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; plc-manual-fetch/1.0)'})
    tam = dich + '.dang-tai'
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(tam, 'wb') as f:
            cuoi = _mien(r.geturl())
            if not any(_khop(cuoi, m) for m in hop_le):
                raise SystemExit('Từ chối: link chuyển hướng sang %s (không phải nguồn chính hãng).' % cuoi)
            dau = r.read(5)
            if dau != b'%PDF-':
                raise SystemExit('File tải về không phải PDF (có thể là trang đăng nhập hoặc trang web). '
                                 'Nhờ người dùng tự tải trên trình duyệt rồi dùng lệnh "them".')
            f.write(dau)
            tong = 5
            while True:
                b = r.read(1 << 16)
                if not b:
                    break
                tong += len(b)
                if tong > GIOI_HAN_MB << 20:
                    raise SystemExit('File lớn hơn %d MB, dừng tải.' % GIOI_HAN_MB)
                f.write(b)
    except SystemExit:
        if os.path.exists(tam):
            os.remove(tam)
        raise
    except Exception as e:
        if os.path.exists(tam):
            os.remove(tam)
        raise SystemExit('Tải không được (%s). Nhờ người dùng tự tải rồi dùng lệnh "them".' % e)
    os.replace(tam, dich)
    print('Đã tải: %s (%.1f MB) từ %s' % (dich, os.path.getsize(dich) / 1048576.0, host))
    _ghi_muc_luc(a, a.ho_so, ten, url)
    return 0


def them(a):
    src = a.file
    if not os.path.isfile(src) or not src.lower().endswith('.pdf'):
        raise SystemExit('Không thấy file PDF: ' + src)
    with open(src, 'rb') as f:
        if f.read(5) != b'%PDF-':
            raise SystemExit('File không phải PDF thật.')
    thu_muc = os.path.join(goc(a), a.ho_so)
    os.makedirs(thu_muc, exist_ok=True)
    dich = os.path.join(thu_muc, os.path.basename(src))
    if os.path.abspath(src) != os.path.abspath(dich):
        shutil.copy2(src, dich)
    print('Đã thêm:', dich)
    _ghi_muc_luc(a, a.ho_so, os.path.basename(src), 'người dùng cung cấp')
    return 0


def _ghi_muc_luc(a, ho_so, ten, nguon):
    khoi_tao_im = os.path.join(goc(a), 'MUC-LUC.md')
    if not os.path.exists(khoi_tao_im):
        with open(khoi_tao_im, 'w', encoding='utf-8') as f:
            f.write('# MỤC LỤC MANUAL\n\n| Hồ sơ | File | Số trang | Nguồn | Ngày |\n|---|---|---|---|---|\n')
    with open(khoi_tao_im, 'a', encoding='utf-8') as f:
        f.write('| %s | %s | (chưa chuyển chữ) | %s | %s |\n' % (ho_so, ten, nguon, datetime.date.today().isoformat()))


# ---------------------------------------------------------------- chuyển chữ
def _chu_pdftotext(pdf):
    r = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', pdf, '-'], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode('utf-8', 'replace')[:300])
    pages = r.stdout.decode('utf-8', 'replace').split('\f')
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    return pages


def _chu_pypdf(pdf):
    import pypdf
    rd = pypdf.PdfReader(pdf)
    out = []
    for p in rd.pages:
        try:
            out.append(p.extract_text() or '')
        except Exception:
            out.append('')
    return out


def chuyen_chu(a):
    g = goc(a)
    ra_goc = os.path.join(g, '_chu')
    co_pt = shutil.which('pdftotext')
    tong = 0
    for d, dirs, fs in os.walk(g):
        if os.path.abspath(d).startswith(os.path.abspath(ra_goc)):
            continue
        for fn in sorted(fs):
            if not fn.lower().endswith('.pdf'):
                continue
            pdf = os.path.join(d, fn)
            rel = os.path.relpath(pdf, g)
            out = os.path.join(ra_goc, os.path.splitext(rel)[0] + '.txt')
            if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(pdf):
                continue
            os.makedirs(os.path.dirname(out), exist_ok=True)
            try:
                pages = _chu_pdftotext(pdf) if co_pt else _chu_pypdf(pdf)
            except ImportError:
                raise SystemExit('Không có pdftotext hay pypdf. Chạy: python -m pip install pypdf')
            except Exception as e:
                print('LỖI đọc %s: %s' % (rel, e))
                continue
            trong = 0
            with open(out, 'w', encoding='utf-8', newline='\n') as f:
                for i, p in enumerate(pages, 1):
                    f.write('==== TRANG %d ====\n' % i)
                    p = '\n'.join(x.rstrip() for x in p.splitlines())
                    if len(p.strip()) < 20:
                        trong += 1
                        f.write('(trang không có chữ: hình ảnh hoặc trang trắng)\n')
                    else:
                        f.write(p.strip('\n') + '\n')
            tong += 1
            print('%5d trang, %4d trang không chữ  %s' % (len(pages), trong, rel))
            if pages and trong > len(pages) * 0.5:
                print('      → phần lớn là ảnh scan: dùng OCR (Windows): powershell -NoProfile -ExecutionPolicy Bypass '
                      '-File "%s" -Pdf "%s" -Out "%s"' % (os.path.join(THU_MUC, 'ocr-pdf.ps1'), pdf, out))
    print('Đã chuyển %d file mới.' % tong if tong else 'Không có PDF mới cần chuyển.')
    return 0


# ---------------------------------------------------------------- tra
def _files(a, loc):
    g = os.path.join(goc(a), '_chu')
    out = []
    for d, _, fs in os.walk(g):
        for f in fs:
            if f.endswith('.txt'):
                p = os.path.join(d, f)
                rel = os.path.relpath(p, g).replace('\\', '/')
                if all(x.lower() in rel.lower() for x in loc):
                    out.append((rel, p))
    return sorted(out)


def trang(a):
    fs = _files(a, [a.ten])
    if not fs:
        print('Không thấy file chứa:', a.ten)
        return 1
    if len(fs) > 1:
        print('Nhiều file khớp, ghi rõ hơn:')
        for r, _ in fs:
            print('  ', r)
        return 1
    rel, p = fs[0]
    den = a.den or a.tu
    print('### %s  trang %d–%d' % (rel, a.tu, den))
    hien = False
    with open(p, encoding='utf-8') as f:
        for line in f:
            m = TRANG.match(line.rstrip('\n'))
            if m:
                n = int(m.group(1))
                if n > den:
                    break
                hien = n >= a.tu
            if hien:
                sys.stdout.write(line)
    return 0


def tra(a):
    mau = ' '.join(a.mau)
    if a.r:
        pats = [re.compile(mau, re.I)]
    elif a.a:
        pats = [re.compile(re.escape(w), re.I) for w in mau.split()]
    else:
        cum = r'\s+'.join(re.escape(w) for w in mau.split())
        pats = [re.compile((r'\b%s\b' if a.w else '%s') % cum, re.I)]
    hits, per = [], {}
    fs = _files(a, a.f or [])
    if not fs:
        print('Chưa có bản chữ nào. Chạy: python tai_lieu.py chuyen-chu')
        return 1
    for rel, p in fs:
        with open(p, encoding='utf-8') as f:
            lines = f.read().split('\n')
        page, pg = 0, []
        for line in lines:
            m = TRANG.match(line)
            if m:
                page = int(m.group(1))
            pg.append(page)
        for i, line in enumerate(lines):
            if TRANG.match(line):
                continue
            if all(pt.search(line) for pt in pats):
                per[rel] = per.get(rel, 0) + 1
                hits.append((rel, pg[i], i, lines))
    if not hits:
        print('Không thấy:', mau)
        return 1
    print('%d kết quả trong %d file' % (len(hits), len(per)))
    if len(hits) > a.m:
        for rel, n in sorted(per.items(), key=lambda x: -x[1]):
            print('  %5d  %s' % (n, rel))
        print('(hiện %d kết quả đầu; thu hẹp bằng -f hoặc tăng -m)' % a.m)
    for rel, page, i, lines in hits[:a.m]:
        lo, hi = max(0, i - a.c), min(len(lines), i + a.c + 1)
        print('--- %s | trang %d' % (rel, page))
        for j in range(lo, hi):
            if not TRANG.match(lines[j]):
                print(('> ' if j == i else '  ') + lines[j].strip())
    return 0


def muc_luc(a):
    p = os.path.join(goc(a), 'MUC-LUC.md')
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            print(f.read())
    for rel, _ in _files(a, []):
        print('  bản chữ:', rel)
    return 0


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Quản lý manual PLC trên máy người dùng.')
    ap.add_argument('--goc', help='thư mục tài liệu (mặc định ./tai-lieu-plc)')
    sub = ap.add_subparsers(dest='lenh')
    sub.add_parser('moi-truong')
    sub.add_parser('khoi-tao')
    p = sub.add_parser('tai')
    p.add_argument('url')
    p.add_argument('--ho-so', required=True)
    p.add_argument('--ten')
    p.add_argument('--cho-phep-mien', action='append')
    p = sub.add_parser('them')
    p.add_argument('file')
    p.add_argument('--ho-so', required=True)
    sub.add_parser('chuyen-chu')
    p = sub.add_parser('tra')
    p.add_argument('mau', nargs='+')
    p.add_argument('-f', action='append')
    p.add_argument('-c', type=int, default=0)
    p.add_argument('-m', type=int, default=30)
    p.add_argument('-r', action='store_true')
    p.add_argument('-w', action='store_true')
    p.add_argument('-a', action='store_true')
    p = sub.add_parser('trang')
    p.add_argument('ten')
    p.add_argument('tu', type=int)
    p.add_argument('den', type=int, nargs='?')
    sub.add_parser('muc-luc')
    a = ap.parse_args()
    f = {'moi-truong': moi_truong, 'khoi-tao': khoi_tao, 'tai': tai, 'them': them, 'chuyen-chu': chuyen_chu,
         'tra': tra, 'trang': trang, 'muc-luc': muc_luc}.get(a.lenh)
    if not f:
        print(__doc__)
        return 0
    return f(a)


if __name__ == '__main__':
    sys.exit(main())
