# -*- coding: utf-8 -*-
"""CHUẨN BỊ ĐƯA CODE VÀO PHẦN MỀM LẬP TRÌNH (XDPPro / GX Works2).

    python xuat_phan_mem.py ban-dan    du-an/may-ep --plc xinje-xd       # -> chuong-trinh-xdppro.txt (dán được)
    python xuat_phan_mem.py chu-thich  du-an/may-ep --plc xinje-xd       # -> chu-thich-dia-chi.csv
    python xuat_phan_mem.py them-chu-thich du-an/may-ep/may-ep.xdp --plc xinje-xd --io du-an/may-ep/io.csv
                                       # -> may-ep-chu-thich.xdp (BẢN SAO có chú thích địa chỉ tiếng Việt)

XDPPro (đã kiểm với XDPPro 3.8.0, xem references/dua-code-vao-phan-mem.md):
- Dán ở View → Show Instruction List/Ladder. Dòng bắt đầu bằng ";" thành chú thích dòng.
- Chú thích dòng lưu bằng bảng mã ANSI của Windows → phải viết KHÔNG DẤU (công cụ tự bỏ dấu).
- Chú thích dòng chỉ đặt trước lệnh ĐẦU MẠCH (LD…) hoặc trước GROUP (thành tên nhóm). Ghi chú cuối các dòng khác bị bỏ
  khỏi bản dán; tên địa chỉ có dấu đưa vào file .xdp bằng lệnh them-chu-thich.
- Chú thích địa chỉ nằm trong plc1\\regcomment.xmd của file .xdp (zip), Unicode hiện đúng tiếng Việt có dấu.
GX Works2: bản dán và cách nhập chú thích CHƯA KIỂM trên máy thật.
"""
import argparse
import csv
import html
import io as _io
import os
import re
import sys
import unicodedata
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plc_core as pc  # noqa: E402
import truc_quan as tq  # noqa: E402

TIEP_DIEM = re.compile(r'^(LD|AND|OR|ANI|ORI|ANB|ORB|MPS|MRD|INV|MEP|MEF)', re.I)   # lệnh còn đang ở giữa mạch
DAU_MACH = re.compile(r'^(LD|LDI|LDP|LDF|LDD|LDDI|LD[<>=]|LDD[<>=]|DLD[<>=]|STL|P\d+|I\d+|FOR|NEXT|MCR|END|FEND|SRET|RET)\b', re.I)


def khong_dau(s):
    s = s.replace('đ', 'd').replace('Đ', 'D')
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    s = s.replace('→', '->').replace('≤', '<=').replace('≥', '>=').replace('–', '-').replace('—', '-').replace('…', '...')
    s = s.replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'").replace('×', 'x').replace('µ', 'u')
    return ''.join(c if ord(c) < 128 else '?' for c in s)


def tim_chuong_trinh(thu_muc):
    for ten in ('chuong-trinh.txt',):
        p = os.path.join(thu_muc, ten)
        if os.path.isfile(p):
            return p
    ds = sorted(f for f in os.listdir(thu_muc) if f.startswith('chuong-trinh') and f.endswith('.txt')
                and 'xdppro' not in f and 'gxworks' not in f)
    if not ds:
        raise SystemExit('Không thấy chuong-trinh*.txt trong %s' % thu_muc)
    return os.path.join(thu_muc, ds[-1])


def ban_dan(thu_muc, plc):
    """Bản dán vào XDPPro / GX Works2: chú thích dòng không dấu, chỉ trước lệnh đầu mạch / GROUP."""
    src = tim_chuong_trinh(thu_muc)
    ra = []
    bo = 0
    truoc = ''                      # mã lệnh ngay trước (để biết đang ở giữa mạch hay đầu mạch)
    for line in pc.doc_file(src).splitlines():
        s = line.translate(pc.FULLWIDTH).strip()
        if not s:
            continue
        gc = ''
        for sep in (';', '//'):
            j = s.find(sep)
            if j >= 0:
                gc = s[j + len(sep):].strip()
                s = s[:j].strip()
                break
        gc = re.sub(r'@bo-qua\S*', '', gc).strip()
        if not s:
            if gc:
                ra.append(';' + khong_dau(gc))
            continue
        tok = s.split()
        if len(tok) > 1 and tok[0].isdigit():
            tok = tok[1:]
        lenh = ' '.join(tok)
        ma = tok[0].upper()
        dau_mach = ma == 'GROUP' or (DAU_MACH.match(ma) and not TIEP_DIEM.match(truoc))
        if gc and dau_mach:
            ra.append(';' + khong_dau(gc))
        elif gc:
            bo += 1
        ra.append(lenh)
        truoc = ma
    duoi = 'xdppro' if plc.startswith('xinje') else 'gxworks2'
    dich = os.path.join(thu_muc, 'chuong-trinh-%s.txt' % duoi)
    for x in ra:
        assert all(ord(c) < 128 for c in x), x
    with open(dich, 'w', encoding='ascii', newline='\r\n') as f:
        f.write('\n'.join(ra) + '\n')
    return dich, len([x for x in ra if not x.startswith(';')]), len([x for x in ra if x.startswith(';')]), bo


def danh_sach_chu_thich(thu_muc, plc, io_path=None):
    """[(địa chỉ, chú thích có dấu)] từ bảng I/O + tên tín hiệu lấy từ ghi chú chương trình."""
    hs = pc.doc_ho_so(plc)
    src = tim_chuong_trinh(thu_muc)
    van_ban = pc.doc_file(src)
    ds = pc.doc_chuong_trinh(van_ban, hs)
    io_path = io_path or os.path.join(thu_muc, 'io.csv')
    bang_io = pc.doc_bang_io(io_path, hs) if os.path.isfile(io_path) else []
    ra, co = [], set()
    for t in tq.chon_tin_hieu(hs, ds, bang_io, van_ban, toi_da_noi_bo=200):
        if t.nhan and t.ten not in co and t.th.loai == 'tb':
            co.add(t.ten)
            ra.append((t.ten, re.sub(r'\s+', ' ', t.nhan)[:40]))
    return ra


def ghi_chu_thich_csv(thu_muc, plc):
    ds = danh_sach_chu_thich(thu_muc, plc)
    dich = os.path.join(thu_muc, 'chu-thich-dia-chi.csv')
    with open(dich, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['dia_chi', 'chu_thich'])
        w.writerows(ds)
    return dich, len(ds)


def them_chu_thich(xdp, plc, io_path=None, ra=None):
    """Chép file .xdp sang bản mới có chú thích địa chỉ. KHÔNG sửa file gốc."""
    thu_muc = os.path.dirname(os.path.abspath(xdp))
    ds = danh_sach_chu_thich(thu_muc, plc, io_path)
    ra = ra or os.path.splitext(xdp)[0] + '-chu-thich.xdp'
    if os.path.abspath(ra) == os.path.abspath(xdp):
        raise SystemExit('File ra phải khác file gốc.')
    if os.path.exists(ra):
        raise SystemExit('%s đã có. Xóa hoặc chọn tên khác (--ra), công cụ không ghi đè.' % ra)
    zi = zipfile.ZipFile(xdp)
    tim = [it for it in zi.infolist() if it.orig_filename.replace('/', '\\').lower().endswith('regcomment.xmd')]
    if len(tim) != 1:
        raise SystemExit('Không tìm thấy đúng một regcomment.xmd trong %s (thấy %d).' % (xdp, len(tim)))
    goc = zi.read(tim[0].filename).decode('utf-8-sig')
    da_co = set(re.findall(r'<RegName>([^<]+)</RegName>', goc))
    da_co |= {x.split(':', 1)[0].strip() for x in re.findall(r'^[A-Z]+\d+:.*$', goc, re.M)}
    moi = [(a, c) for a, c in ds if a not in da_co]
    them = ''.join('<RegComment><RegName>%s</RegName><Comment>%s</Comment></RegComment>' % (a, html.escape(c, quote=False))
                   for a, c in moi)
    if '<RegComments />' in goc:
        sua = goc.replace('<RegComments />', '<RegComments>%s</RegComments>' % them, 1)
    elif '</RegComments>' in goc:
        sua = goc.replace('</RegComments>', them + '</RegComments>', 1)
    else:
        raise SystemExit('regcomment.xmd không có thẻ RegComments: định dạng lạ, không dám sửa.')
    zo = zipfile.ZipFile(ra, 'w', zipfile.ZIP_DEFLATED)
    for it in zi.infolist():
        b = zi.read(it.filename)
        if it is tim[0]:
            b = sua.encode('utf-8')
        z = zipfile.ZipInfo(it.orig_filename, it.date_time)
        z.filename = it.orig_filename          # giữ dấu "\" trong tên mục như XDPPro
        z.compress_type = zipfile.ZIP_DEFLATED
        z.external_attr = it.external_attr
        zo.writestr(z, b)
    zo.close()
    return ra, len(moi), len(ds) - len(moi)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Chuẩn bị đưa code vào XDPPro / GX Works2.')
    ap.add_argument('lenh', choices=['ban-dan', 'chu-thich', 'them-chu-thich'])
    ap.add_argument('duong_dan', help='thư mục dự án (ban-dan, chu-thich) hoặc file .xdp (them-chu-thich)')
    ap.add_argument('--plc', required=True)
    ap.add_argument('--io')
    ap.add_argument('--ra')
    a = ap.parse_args()
    if a.lenh == 'ban-dan':
        dich, n, c, bo = ban_dan(a.duong_dan, a.plc)
        print('Đã tạo: %s (%d lệnh, %d dòng chú thích không dấu%s)' % (
            os.path.abspath(dich), n, c, ', %d ghi chú giữa mạch đưa sang chú thích địa chỉ' % bo if bo else ''))
        if not a.plc.startswith('xinje'):
            print('LƯU Ý: cách dán vào GX Works2 CHƯA KIỂM trên máy thật — xem references/dua-code-vao-phan-mem.md.')
        return 0
    if a.lenh == 'chu-thich':
        dich, n = ghi_chu_thich_csv(a.duong_dan, a.plc)
        print('Đã tạo: %s (%d địa chỉ)' % (os.path.abspath(dich), n))
        return 0
    if not a.plc.startswith('xinje'):
        print('them-chu-thich chỉ dùng cho file .xdp của XDPPro.')
        return 2
    ra, n, bo = them_chu_thich(a.duong_dan, a.plc, a.io, a.ra)
    print('Đã tạo bản sao có chú thích: %s (%d địa chỉ mới%s). File gốc không đổi.' % (
        os.path.abspath(ra), n, ', %d đã có sẵn nên giữ nguyên' % bo if bo else ''))
    print('Mở bản sao bằng XDPPro, kiểm: số bước không đổi, Grammar Check không lỗi, chú thích hiện đúng.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
