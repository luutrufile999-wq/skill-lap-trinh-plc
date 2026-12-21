# -*- coding: utf-8 -*-
"""BẢN ĐẶC TẢ MÁY (DAC-TA.md): tạo, kiểm, xuất trang có LƯU ĐỒ cho khách duyệt.

    python dac_ta.py tao   du-an/may-ep-nap --ten "Máy ép nắp chai"   # tạo hồ sơ dự án từ mẫu (không ghi đè)
    python dac_ta.py kiem  du-an/may-ep-nap                           # kiểm đủ / khớp: sẵn sàng viết code chưa
    python dac_ta.py html  du-an/may-ep-nap                           # -> DAC-TA.html (lưu đồ, bảng I/O, câu hỏi còn mở)
    python dac_ta.py duyet du-an/may-ep-nap                           # ghi "ĐÃ DUYỆT <ngày>" (chỉ khi kiểm sạch)

Kiểm gồm: chỗ chưa điền <…>, câu hỏi còn CHỜ, bảng bước (bước đích có thật, quá giờ phải có mã lỗi, mã lỗi có
trong bảng lỗi), địa chỉ X/Y nhắc tới có trong io.csv, mỗi tiêu chí nghiệm thu NTx có kịch bản thử (nếu đã có
kich-ban.kb), trạng thái duyệt.
Mã thoát của "kiem": 0 = SẴN SÀNG VIẾT CODE (đã duyệt, không còn gì mở); 1 = chưa.
"""
import argparse
import datetime
import hashlib
import html
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plc_core as pc  # noqa: E402

THU_MUC = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(THU_MUC)
MAU = os.path.join(SKILL, 'templates', 'ho-so-du-an')
CHUA_DIEN = re.compile(r'<(…|\.\.\.|[^<>\n]{1,60}?)>')


# ---------------------------------------------------------------- đọc
def _bo_ghi_chu(text):
    return re.sub(r'<!--.*?-->', '', text, flags=re.S)


def _o(dong):
    return [c.strip() for c in dong.strip().strip('|').split('|')]


def doc_bang(text):
    """Mọi bảng trong đoạn văn bản: [(tiêu đề cột, [dict hàng])]."""
    ra = []
    d = text.splitlines()
    i = 0
    while i < len(d):
        if d[i].strip().startswith('|') and i + 1 < len(d) and re.match(r'^\s*\|?\s*:?-{2,}', d[i + 1]):
            dau = _o(d[i])
            hang = []
            j = i + 2
            while j < len(d) and d[j].strip().startswith('|'):
                o = (_o(d[j]) + [''] * len(dau))[:len(dau)]
                hang.append(dict(zip(dau, o)))
                j += 1
            ra.append((dau, hang))
            i = j
        else:
            i += 1
    return ra


def dau_noi_dung(dt):
    """Dấu của nội dung đã duyệt: mục 2–13 (bỏ ghi chú ẩn, bỏ khoảng trắng thừa)."""
    s = ''.join('%d%s' % (k, re.sub(r'\s+', ' ', dt.muc[k][1]).strip()) for k in sorted(dt.muc) if 2 <= k <= 13)
    return hashlib.sha1(s.encode('utf-8')).hexdigest()[:12]


class DacTa:
    def __init__(self, thu_muc, io=None, kb=None):
        self.thu_muc = thu_muc
        self.io = io or os.path.join(thu_muc, 'io.csv')
        self.kb = kb or os.path.join(thu_muc, 'kich-ban.kb')
        self.duong_dan = os.path.join(thu_muc, 'DAC-TA.md')
        self.goc = pc.doc_file(self.duong_dan)
        self.text = _bo_ghi_chu(self.goc)
        self.muc = {}           # số mục -> (tiêu đề, nội dung)
        phan = re.split(r'^##\s+(\d+)\.\s*(.*)$', self.text, flags=re.M)
        for k in range(1, len(phan), 3):
            self.muc[int(phan[k])] = (phan[k + 1].strip(), phan[k + 2])
        self.thong_tin = {}
        for _, hang in doc_bang(self.muc.get(1, ('', ''))[1]):
            for h in hang:
                if 'Mục' in h:
                    self.thong_tin[h['Mục']] = h.get('Nội dung', '')
        m = re.search(r'^#\s+(.+)$', self.text, re.M)
        self.tieu_de = m.group(1).strip() if m else 'Bản đặc tả máy'

    def bang(self, so, cot):
        """Bảng đầu tiên trong mục `so` có cột `cot`."""
        for dau, hang in doc_bang(self.muc.get(so, ('', ''))[1]):
            if cot in dau:
                return hang
        return []

    # ---------------------------------------------------------- bảng bước
    def buoc(self):
        """Trả về (ds_buoc theo thứ tự, chuyen, qua_gio). ds_buoc: [{so, ten, ra}]; chuyen: [(tu, den, dieu_kien)];
        qua_gio: [(buoc, thoi_gian, ma_loi)]."""
        ds, theo_so, chuyen, qua_gio = [], {}, [], []
        hien = None
        for h in self.bang(6, 'Sang bước'):
            so = h.get('Bước', '').strip()
            if so:
                hien = so
            if hien is None:
                continue
            if hien not in theo_so:
                b = {'so': hien, 'ten': h.get('Tên bước', ''), 'ra': h.get('Ngõ ra bật', '')}
                theo_so[hien] = b
                ds.append(b)
            else:
                if h.get('Tên bước') and not theo_so[hien]['ten']:
                    theo_so[hien]['ten'] = h['Tên bước']
            dk = h.get('Chờ điều kiện', '')
            for den in re.findall(r'\d+', h.get('Sang bước', '')):
                chuyen.append((hien, den, dk))
            tg = h.get('Quá giờ', '').strip()
            if tg and tg not in ('—', '-'):
                ma = re.findall(r'\d+', h.get('Lỗi', ''))
                qua_gio.append((hien, tg, ma[0] if ma else ''))
        return ds, chuyen, qua_gio

    def ma_loi(self):
        r = {}
        for h in self.bang(9, 'Mã'):
            m = re.findall(r'\d+', h.get('Mã', ''))
            if m:
                r[m[0]] = h.get('Tên lỗi', '')
        return r


# ---------------------------------------------------------------- kiểm
def kiem(dt, in_ra=True):
    loi, cho, chua, ghi = [], [], [], []
    # chỗ chưa điền, theo mục
    for so, (ten, nd) in sorted(dt.muc.items()):
        n = len(CHUA_DIEN.findall(nd))
        if n:
            chua.append('Mục %d %s: còn %d chỗ <…> chưa điền' % (so, ten, n))
    for so, ten in ((1, 'Thông tin chung'), (2, 'Mô tả máy'), (3, 'Thiết bị'), (5, 'Chế độ vận hành'),
                    (6, 'Chu trình tự động'), (7, 'Tình huống đặc biệt'), (8, 'An toàn'), (9, 'Báo lỗi'),
                    (12, 'Tiêu chí nghiệm thu'), (13, 'Câu hỏi còn mở'), (14, 'Lịch sử')):
        if so not in dt.muc:
            loi.append('Thiếu mục %d (%s)' % (so, ten))
    # câu hỏi còn mở
    for h in dt.bang(13, 'Trạng thái'):
        tt = h.get('Trạng thái', '')
        if 'CHỜ' in tt.upper() or not tt.strip():
            cho.append('Câu %s: %s' % (h.get('#', '?'), h.get('Câu hỏi / giả định', '')))
    # bảng bước
    ds, chuyen, qua_gio = dt.buoc()
    co = {b['so'] for b in ds}
    if not ds:
        loi.append('Mục 6: chưa có bảng bước (cột Bước, Tên bước, Ngõ ra bật, Chờ điều kiện, Sang bước, Quá giờ, Lỗi)')
    elif '0' not in co:
        ghi.append('Mục 6: không có bước 0 (bước đứng yên / chờ Start)')
    for tu, den, dk in chuyen:
        if den not in co:
            loi.append('Mục 6: bước %s chuyển sang bước %s nhưng không có bước %s' % (tu, den, den))
    for b in ds:
        if not any(t == b['so'] for t, _, _ in chuyen):
            ghi.append('Mục 6: bước %s (%s) không có đường chuyển sang bước nào' % (b['so'], b['ten']))
    ma = dt.ma_loi()
    for b, tg, m in qua_gio:
        if not m:
            loi.append('Mục 6: bước %s có quá giờ %s nhưng chưa ghi mã lỗi' % (b, tg))
        elif m not in ma:
            loi.append('Mục 6: bước %s báo lỗi mã %s nhưng mục 9 không có mã %s' % (b, m, m))
    # địa chỉ X/Y có trong io.csv
    io = dt.io
    if os.path.isfile(io):
        co_io = set()
        for x in pc.doc_file(io).splitlines()[1:]:
            c = x.split(',')[0].strip().upper()
            if c:
                co_io.add(c)
        nhac = set()
        for so in (3, 6, 7, 8, 9):
            nhac |= set(re.findall(r'\b([XY]\d+)\b', dt.muc.get(so, ('', ''))[1]))
        thieu = sorted(nhac - co_io, key=lambda s: (s[0], int(s[1:])))
        if thieu:
            loi.append('Địa chỉ nhắc trong đặc tả nhưng không có trong io.csv: %s' % ', '.join(thieu))
    else:
        chua.append('Chưa có io.csv (bảng vào/ra)')
    # tiêu chí nghiệm thu <-> kịch bản thử
    nt = [re.findall(r'NT\d+', h.get('Mã', '')) for h in dt.bang(12, 'Mã')]
    nt = [x[0] for x in nt if x]
    if not nt:
        chua.append('Mục 12: chưa có tiêu chí nghiệm thu NT1, NT2…')
    kb = dt.kb
    if os.path.isfile(kb) and nt:
        ten_kb = ' '.join(x for x in pc.doc_file(kb).splitlines() if x.strip().upper().startswith('KICH_BAN'))
        co_kb = set(re.findall(r'NT\d+', ten_kb))
        if co_kb:
            thieu = [x for x in nt if x not in co_kb]
            if thieu:
                ghi.append('Tiêu chí nghiệm thu chưa có kịch bản thử: %s (đặt tên "KICH_BAN NTx. …")' % ', '.join(thieu))
    # trạng thái
    tt = dt.thong_tin.get('Trạng thái', '')
    da_duyet = 'DUYỆT' in tt.upper()
    m_dau = re.search(r'<!--\s*dau-duyet:\s*(\w+)\s*-->', dt.goc)
    if da_duyet and (not m_dau or m_dau.group(1) != dau_noi_dung(dt)):
        loi.append('Bản đặc tả đã bị SỬA SAU KHI DUYỆT: tăng "Phiên bản đặc tả", ghi mục 14, đưa khách xem lại rồi chạy "duyet"')
        da_duyet = False
    ket = ''
    if loi or cho or chua:
        ket = 'CHƯA SẴN SÀNG — còn %d lỗi, %d câu hỏi CHỜ, %d chỗ chưa điền' % (len(loi), len(cho), len(chua))
    elif not da_duyet:
        ket = 'ĐỦ ĐỂ TRÌNH KHÁCH DUYỆT — chưa duyệt nên CHƯA được viết code'
    else:
        ket = 'SẴN SÀNG VIẾT CODE (đã duyệt: %s)' % tt
    kq = {'loi': loi, 'cho': cho, 'chua': chua, 'ghi': ghi, 'da_duyet': da_duyet, 'ket': ket,
          'san_sang': not (loi or cho or chua) and da_duyet, 'du_trinh': not (loi or cho or chua)}
    if in_ra:
        print('=== KIỂM BẢN ĐẶC TẢ: %s ===' % dt.duong_dan)
        print('Phiên bản %s | Trạng thái: %s' % (dt.thong_tin.get('Phiên bản đặc tả', '?'), tt or '?'))
        print('Bảng bước: %d bước, %d đường chuyển, %d quá giờ | %d mã lỗi | %d tiêu chí nghiệm thu'
              % (len(ds), len(chuyen), len(qua_gio), len(ma), len(nt)))
        for nhan, ds_ in (('LỖI', loi), ('CHỜ KHÁCH TRẢ LỜI', cho), ('CHƯA ĐIỀN', chua), ('LƯU Ý', ghi)):
            for x in ds_:
                print('[%s] %s' % (nhan, x))
        print('KẾT LUẬN:', ket)
    return kq


# ---------------------------------------------------------------- lưu đồ (SVG)
def _cat_chu(s, n):
    s = re.sub(r'\s+', ' ', (s or '').strip())
    if not s:
        return []
    tu, dong, hien = s.split(' '), [], ''
    for w in tu:
        if len(hien) + len(w) + 1 > n and hien:
            dong.append(hien)
            hien = w
        else:
            hien = (hien + ' ' + w).strip()
    if hien:
        dong.append(hien)
    return dong


def _t(x, y, s, **kw):
    a = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
    return '<text x="%.1f" y="%.1f" %s>%s</text>' % (x, y, a, html.escape(s))


def ve_luu_do(dt):
    ds, chuyen, qua_gio = dt.buoc()
    if not ds:
        return '<p class="nhat">(Chưa có bảng bước để vẽ lưu đồ.)</p>'
    ma = dt.ma_loi()
    vi_tri = {b['so']: i for i, b in enumerate(ds)}
    W, X_LOI, W_LOI = 300, 10, 190
    X = X_LOI + W_LOI + 110          # mép trái hộp bước
    NHAN = 22                        # số chữ mỗi dòng nhãn điều kiện (vừa nửa phải hộp)
    CPL = 40                          # số chữ mỗi dòng trong hộp
    # đường chuyển: kề dưới (vẽ thẳng) và còn lại (đi làn bên phải)
    ke, vong = {}, []
    for tu, den, dk in chuyen:
        if den not in vi_tri:
            continue
        if vi_tri[den] == vi_tri[tu] + 1:
            ke.setdefault(tu, []).append(dk)
        else:
            vong.append((tu, den, dk))
    # chiều cao hộp và khoảng cách
    y = 20
    hop = {}
    for i, b in enumerate(ds):
        tieu = 'Bước %s · %s' % (b['so'], b['ten'] or '')
        d_tieu = _cat_chu(tieu, CPL - 4)
        d_ra = _cat_chu('Ra: ' + b['ra'], CPL) if b['ra'] and b['ra'].strip() not in ('—', '-') else []
        h = 14 + 17 * len(d_tieu) + 15 * len(d_ra) + 8
        hop[b['so']] = (y, h, d_tieu, d_ra)
        nhan = []
        for j, dk in enumerate(ke.get(b['so'], [])):
            nhan += _cat_chu(('hoặc: ' if j else '') + dk, NHAN) or ['']
        y += h + max(34, 14 + 14 * len(nhan))
    cao = y + 10
    so_lan = len(vong)
    X_LAN = X + W + 26
    rong = X_LAN + 20 * max(so_lan, 1) + 10
    p = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
         'font-family="Segoe UI, Roboto, Arial, sans-serif" font-size="13" class="luu-do">' % (rong, cao, rong, cao),
         '<defs><marker id="mui" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
         '<path d="M0,0 L10,5 L0,10 z" fill="#334155"/></marker>'
         '<marker id="mui-do" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
         '<path d="M0,0 L10,5 L0,10 z" fill="#dc2626"/></marker></defs>']
    # hộp bước
    for i, b in enumerate(ds):
        yb, h, d_tieu, d_ra = hop[b['so']]
        dau = i == 0
        p.append('<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s" stroke="%s" stroke-width="1.6"/>'
                 % (X, yb, W, h, 18 if dau else 8, '#ecfdf5' if dau else '#eff6ff', '#059669' if dau else '#2563eb'))
        yy = yb + 20
        for d in d_tieu:
            p.append(_t(X + W / 2, yy, d, text_anchor='middle', font_weight='700', fill='#0f172a'))
            yy += 17
        for d in d_ra:
            p.append(_t(X + W / 2, yy, d, text_anchor='middle', fill='#b45309', font_size='12.5'))
            yy += 15
        # nối xuống bước kế
        if b['so'] in ke and i + 1 < len(ds):
            y1 = yb + h
            y2 = hop[ds[i + 1]['so']][0]
            p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#334155" stroke-width="1.6" marker-end="url(#mui)"/>'
                     % (X + W / 2, y1, X + W / 2, y2 - 1))
            yy = y1 + 16
            for j, dk in enumerate(ke[b['so']]):
                for d in (_cat_chu(('hoặc: ' if j else '') + dk, NHAN) or ['']):
                    p.append(_t(X + W / 2 + 10, yy, d, fill='#1e3a8a', font_size='12'))
                    yy += 14
    # đường vòng (quay lại / nhảy bước) theo làn bên phải, có số chú giải
    chu_giai = []
    dem_ra, dem_vao = {}, {}
    for k, (tu, den, dk) in enumerate(vong):
        y_tu, h_tu = hop[tu][0], hop[tu][1]
        y_den, h_den = hop[den][0], hop[den][1]
        dem_ra[tu] = dem_ra.get(tu, 0) + 1
        dem_vao[den] = dem_vao.get(den, 0) + 1
        ya = y_tu + h_tu * (0.35 + 0.18 * (dem_ra[tu] - 1))
        yb = y_den + h_den * (0.65 - 0.18 * (dem_vao[den] - 1))
        xl = X_LAN + 20 * k
        p.append('<path d="M%d %.1f H%d V%.1f H%d" fill="none" stroke="#475569" stroke-width="1.4" marker-end="url(#mui)"/>'
                 % (X + W, ya, xl, yb, X + W + 1))
        p.append('<circle cx="%d" cy="%.1f" r="9" fill="#fff" stroke="#475569"/>' % (xl, (ya + yb) / 2))
        p.append(_t(xl, (ya + yb) / 2 + 4, str(k + 1), text_anchor='middle', font_size='11', font_weight='700', fill='#0f172a'))
        chu_giai.append((k + 1, tu, den, dk))
    # nhánh lỗi quá giờ (bên trái)
    da_ve = {}
    for b, tg, m in qua_gio:
        if b not in hop:
            continue
        yb, h = hop[b][0], hop[b][1]
        n = da_ve.get(b, 0)
        da_ve[b] = n + 1
        yl = yb + 6 + n * 46
        ten = ma.get(m, '?')
        dong = _cat_chu('LỖI %s: %s' % (m or '?', ten), 26)[:2]
        hl = 12 + 16 * len(dong)
        p.append('<rect x="%d" y="%d" width="%d" height="%d" rx="6" fill="#fef2f2" stroke="#dc2626" stroke-width="1.4"/>'
                 % (X_LOI, yl, W_LOI, hl))
        for j, d in enumerate(dong):
            p.append(_t(X_LOI + W_LOI / 2, yl + 18 + 16 * j, d, text_anchor='middle', fill='#991b1b', font_weight='600', font_size='12.5'))
        ym = yl + hl / 2
        p.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#dc2626" stroke-width="1.4" stroke-dasharray="5 3" marker-end="url(#mui-do)"/>'
                 % (X, ym, X_LOI + W_LOI + 2, ym))
        d_tg = _cat_chu('quá ' + tg, 15)[:3]
        for j, d in enumerate(d_tg):
            p.append(_t((X + X_LOI + W_LOI) / 2, ym - 5 - 13 * (len(d_tg) - 1 - j), d, text_anchor='middle', fill='#dc2626', font_size='11.5'))
    p.append('</svg>')
    chu_thich = ('<div class="chu-thich" style="margin:6px 0 4px">Hộp xanh: các bước (bước đầu viền xanh lá). '
                 'Mũi tên xuống: chuyển sang bước kế, chữ bên cạnh là điều kiện. Số tròn bên phải: đường quay lại / nhảy bước '
                 '(xem chú giải). Hộp đỏ: lỗi khi ở bước đó quá thời gian. Dừng khẩn, Stop, mất điện: xem mục 7.</div>')
    cg = ''
    if chu_giai:
        cg = ('<div style="margin:8px 0 2px"><b>Đường quay lại / nhảy bước</b> (số tròn trên lưu đồ):<ol style="margin:4px 0">%s</ol></div>'
              % ''.join('<li value="%d">Bước %s → bước %s: %s</li>' % (n, html.escape(tu), html.escape(den), html.escape(dk or '(không ghi điều kiện)'))
                        for n, tu, den, dk in chu_giai))
    return ('<div class="khung-luu-do" style="overflow-x:auto;border:1px solid #e5e7eb;border-radius:8px;padding:8px;background:#fff">%s</div>%s%s'
            % (''.join(p), cg, chu_thich))


# ---------------------------------------------------------------- trang HTML
def bang_io_html(io):
    if not os.path.isfile(io):
        return '<p class="chua-dien">Chưa có io.csv</p>'
    import csv
    hang = list(csv.reader(pc.doc_file(io).splitlines()))
    if not hang:
        return ''
    ten_cot = {'dia_chi': 'Địa chỉ', 'ten': 'Tên', 'loai': 'Loại', 'vai_tro': 'Vai trò', 'ghi_chu': 'Ghi chú'}
    loai = {'vao': 'Vào', 'ra': 'Ra', 'hmi': 'HMI', 'tham_so': 'Thông số', 'noi_bo': 'Bên trong'}
    b = ['<table><thead><tr>%s</tr></thead><tbody>' % ''.join('<th>%s</th>' % ten_cot.get(c.strip(), c) for c in hang[0])]
    for h in hang[1:]:
        if not h or not h[0].strip() or h[0].strip().startswith('#'):
            continue
        h = h + [''] * (len(hang[0]) - len(h))
        o = []
        for k, c in enumerate(h[:len(hang[0])]):
            c = loai.get(c.strip(), c) if hang[0][k].strip() == 'loai' else c
            o.append('<td>%s</td>' % (('<b>%s</b>' % html.escape(c)) if k == 0 else html.escape(c)))
        b.append('<tr>%s</tr>' % ''.join(o))
    b.append('</tbody></table>')
    return ''.join(b)


def xuat_html(dt, luu=None):
    import trang_html as th
    kq = kiem(dt, in_ra=False)
    md = dt.goc
    # chèn lưu đồ sau bảng bước, bảng I/O vào mục 4
    md = re.sub(r'(^##\s+4\.[^\n]*\n)', r'\1<!-- chen:io -->\n', md, count=1, flags=re.M)
    m6 = re.search(r'^##\s+6\.[^\n]*\n', md, re.M)
    if m6:
        sau = re.search(r'^##\s+7\.', md[m6.end():], re.M)
        vt = m6.end() + (sau.start() if sau else len(md) - m6.end())
        md = md[:vt] + '\n### Lưu đồ\n\n<!-- chen:luu-do -->\n\n' + md[vt:]
    than = th.md_sang_html(md, {'io': bang_io_html(dt.io), 'luu_do': '', 'luu-do': ve_luu_do(dt)})
    mau = '#059669' if kq['san_sang'] else ('#2563eb' if kq['du_trinh'] else '#d97706')
    tom = ['<div style="border:2px solid %s;border-radius:10px;padding:10px 14px;margin:8px 0 14px;background:#fff">' % mau,
           '<b style="color:%s">%s</b>' % (mau, html.escape(kq['ket']))]
    muc = [('Cần trả lời', kq['cho']), ('Chưa điền', kq['chua']), ('Lỗi trong bản đặc tả', kq['loi']), ('Lưu ý', kq['ghi'])]
    for nhan, ds in muc:
        if ds:
            tom.append('<div style="margin-top:6px"><b>%s:</b><ul style="margin:2px 0">%s</ul></div>'
                       % (nhan, ''.join('<li>%s</li>' % html.escape(x) for x in ds)))
    tom.append('</div>')
    tom_html = ''.join(tom)
    than = re.sub(r'(</h1>)', lambda m: m.group(1) + tom_html, than, count=1)
    luu = luu or os.path.join(dt.thu_muc, 'DAC-TA.html')
    with open(luu, 'w', encoding='utf-8') as f:
        f.write(th.trang(dt.tieu_de, than, 'DAC-TA.md · phiên bản %s' % dt.thong_tin.get('Phiên bản đặc tả', '?')))
    return luu, kq


# ---------------------------------------------------------------- tạo / duyệt
def tao(thu_muc, ten=None):
    os.makedirs(thu_muc, exist_ok=True)
    ngay = datetime.date.today().strftime('%d/%m/%Y')
    tao_moi = []
    for f in sorted(os.listdir(MAU)):
        dich = os.path.join(thu_muc, f)
        if os.path.exists(dich):
            continue
        s = pc.doc_file(os.path.join(MAU, f))
        if ten:
            s = s.replace('<tên máy>', ten)
        s = s.replace('<ngày>', ngay)
        # CSV có BOM để Excel đọc đúng tiếng Việt
        with open(dich, 'w', encoding='utf-8-sig' if f.endswith('.csv') else 'utf-8', newline='') as g:
            g.write(s)
        tao_moi.append(f)
    return tao_moi


def duyet(dt):
    kq = kiem(dt, in_ra=False)
    sau_sua = [x for x in kq['loi'] if 'SỬA SAU KHI DUYỆT' in x]
    if not kq['du_trinh'] and not (sau_sua and len(kq['loi']) == 1 and not kq['cho'] and not kq['chua']):
        return False, kq['ket']
    ngay = datetime.date.today().strftime('%d/%m/%Y')
    s = dt.goc
    s, n = re.subn(r'(\|\s*Trạng thái\s*\|)[^|\n]*(\|)', r'\1 ĐÃ DUYỆT %s \2' % ngay, s, count=1)
    if not n:
        return False, 'Không tìm thấy dòng "Trạng thái" ở mục 1'
    # ghi xác nhận vào dòng lịch sử cuối cùng
    m = re.search(r'^##\s+14\.', s, re.M)
    if m:
        doan = s[m.start():]
        dong = [l for l in doan.splitlines() if l.strip().startswith('|') and not re.match(r'^\s*\|?\s*:?-{2,}', l)]
        if len(dong) >= 2:
            cuoi = dong[-1]
            o = _o(cuoi)
            o[-1] = 'đã duyệt %s' % ngay
            s = s[:m.start()] + doan.replace(cuoi, '| ' + ' | '.join(o) + ' |', 1)
    s = re.sub(r'\n?<!--\s*dau-duyet:\s*\w+\s*-->\n?', '\n', s).rstrip('\n')
    s += '\n\n<!-- dau-duyet: %s -->\n' % dau_noi_dung(dt)
    with open(dt.duong_dan, 'w', encoding='utf-8') as f:
        f.write(s)
    return True, 'ĐÃ DUYỆT %s' % ngay


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Bản đặc tả máy: tạo, kiểm, xuất trang có lưu đồ, duyệt.')
    ap.add_argument('lenh', choices=['tao', 'kiem', 'html', 'duyet'])
    ap.add_argument('thu_muc', help='thư mục dự án, ví dụ du-an/may-ep-nap')
    ap.add_argument('--ten', help='tên máy (khi tạo)')
    ap.add_argument('--luu', help='file .html (khi xuất)')
    ap.add_argument('--io', help='bảng I/O (mặc định <thư mục>/io.csv)')
    ap.add_argument('--kb', help='file kịch bản (mặc định <thư mục>/kich-ban.kb)')
    a = ap.parse_args()
    if a.lenh == 'tao':
        moi = tao(a.thu_muc, a.ten)
        print('Hồ sơ dự án:', os.path.abspath(a.thu_muc))
        print('Tạo mới:', ', '.join(moi) if moi else '(không có, các file đã có sẵn — không ghi đè)')
        return 0
    if not os.path.isfile(os.path.join(a.thu_muc, 'DAC-TA.md')):
        print('Không có %s. Tạo bằng: dac_ta.py tao %s --ten "…"' % (os.path.join(a.thu_muc, 'DAC-TA.md'), a.thu_muc))
        return 2
    def duong(f):      # tên file trong thư mục dự án, hoặc đường dẫn đầy đủ
        if not f or os.path.exists(f):
            return f
        return os.path.join(a.thu_muc, f)
    dt = DacTa(a.thu_muc, duong(a.io), duong(a.kb))
    if a.lenh == 'kiem':
        return 0 if kiem(dt)['san_sang'] else 1
    if a.lenh == 'html':
        luu, kq = xuat_html(dt, a.luu)
        print('Đã tạo:', os.path.abspath(luu))
        print('KẾT LUẬN:', kq['ket'])
        return 0
    ok, tb = duyet(dt)
    print(('Đã ghi: ' if ok else 'CHƯA DUYỆT ĐƯỢC: ') + tb)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
