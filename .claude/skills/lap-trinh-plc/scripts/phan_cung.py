# -*- coding: utf-8 -*-
"""HỒ SƠ PHẦN CỨNG: hướng dẫn đấu dây từng chân + SƠ ĐỒ ĐẤU DÂY (hình) + danh sách vật tư.

    python phan_cung.py du-an/may-ep-nap                       # đọc io.csv + DAC-TA.md (model PLC)
    python phan_cung.py du-an/may-ep-nap --model XD3-16T-E     # chỉ định model
Tạo (KHÔNG ghi đè file đã có, trừ khi --ghi-de):
    DAU-DAY.md, DAU-DAY.html (có sơ đồ), VAT-TU.md

Chỉ dùng số liệu đã đối chiếu manual (references/kien-thuc-da-kiem.md). Chỗ chưa chắc ghi rõ "CHƯA CHẮC".
AI phải đọc lại bản tạo ra, sửa theo thiết bị thật của khách (mục 3 của DAC-TA.md), rồi mới giao.
"""
import argparse
import csv
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plc_core as pc  # noqa: E402

# số liệu đã kiểm (kien-thuc-da-kiem.md)
SO_LIEU = {
    'xinje': {'nguon_cb_ma': lambda n: 200 if n <= 16 else 400, 'tr_a': '0,3 A/điểm, 0,5 A cho mỗi 4 điểm',
              'rl': '≤250 VAC / ≤30 VDC, 3 A tải trở, 80 VA tải cảm', 'nguon': 'XD-HW tr.97, tr.126, tr.130, tr.131'},
    'fx3u': {'nguon_cb_ma': lambda n: 400 if n <= 32 else 600, 'tr_a': '0,5 A/điểm, 0,8 A cho mỗi chung 4 điểm',
             'rl': '≤240 VAC / ≤30 VDC, 2 A/điểm, 8 A/chung 4 điểm', 'nguon': 'FX-HW tr.50, tr.65, tr.69, tr.71, tr.180, tr.244'},
}


def phan_tich_model(model, plc_id):
    m = (model or '').upper().replace(' ', '')
    kq = {'hang': None, 'so_diem': None, 'ra': None, 'vao': None, 'nguon_ac': None, 'ghi': []}
    if plc_id.startswith('xinje') or m.startswith('XD') or m.startswith('XL'):
        kq['hang'] = 'xinje'
        mm = re.match(r'^X[DL]\d+-(\d+)([A-Z]*)-?([A-Z]*)', m)
        if mm:
            kq['so_diem'] = int(mm.group(1))
            chu = mm.group(2)
            kq['vao'] = 'pnp' if 'P' in chu else 'npn'
            kq['ra'] = 'rt' if 'RT' in chu else ('t' if 'T' in chu else ('r' if 'R' in chu else None))
            kq['nguon_ac'] = mm.group(3) == 'E'
    elif plc_id.startswith('mitsubishi') or m.startswith('FX3U'):
        kq['hang'] = 'fx3u'
        mm = re.match(r'^FX3U-(\d+)M([RTS])/(E|D)(SS|S)?', m)
        if mm:
            kq['so_diem'] = int(mm.group(1))
            kq['ra'] = {'R': 'r', 'S': 'ssr', 'T': 't_source' if mm.group(4) == 'SS' else 't_sink'}[mm.group(2)]
            kq['nguon_ac'] = mm.group(3) == 'E'
            kq['vao'] = 'chon'      # sink/source chọn bằng S/S
    else:
        kq['hang'] = 'khac'
        kq['ghi'].append('PLC này chưa có số liệu đấu dây trong bộ: phải đối chiếu manual đi kèm máy.')
    if plc_id.startswith('fx3u-trung-quoc'):
        kq['hang'] = 'kw3u'
        kq['ghi'].append('FX3U Trung Quốc: cách đấu theo manual KW3U đi kèm máy, sơ đồ dưới đây theo FX3U chuẩn — CHƯA CHẮC, phải đối chiếu nhãn.')
    return kq


def phan_loai(r):
    """Loại thiết bị theo tên + ghi chú + vai trò trong io.csv."""
    s = (r.get('ten', '') + ' ' + r.get('ghi_chu', '')).lower()
    vt = r.get('vai_tro', '')
    nc = 'nc' in vt.split('|') or re.search(r'\bnc\b', s) is not None
    if r['dia_chi'].upper().startswith('X'):
        if 'encoder' in s:
            return 'encoder', nc
        if re.search(r'\bpnp\b', s):
            return 'cb_pnp', nc
        if re.search(r'\bnpn\b', s) or ('cảm biến' in s and 'từ' not in s):
            return 'cb_npn', nc
        if 'cảm biến từ' in s or 'từ xi lanh' in s:
            return 'cb_tu', nc
        return 'tiep_diem', nc
    if 'driver' in s or 'xung' in s or 'pul' in s:
        return 'xung', nc
    if 'contactor' in s or 'motor' in s or 'động cơ' in s or 'bơm' in s or 'quạt' in s:
        return 'contactor', nc
    if ('van' in s or 'solenoid' in s) and ('rơ-le' in s or 'relay' in s):
        return 'van_role', nc
    if 'rơ-le' in s or 'relay' in s:
        return 'role', nc
    if 'van' in s or 'solenoid' in s:
        return 'van', nc
    if 'còi' in s or 'buzzer' in s:
        return 'coi', nc
    if 'đèn' in s:
        return 'den', nc
    return 'tai', nc


TEN_LOAI = {'cb_npn': 'cảm biến NPN 3 dây', 'cb_pnp': 'cảm biến PNP 3 dây', 'cb_tu': 'cảm biến từ xi lanh',
            'tiep_diem': 'nút / công tắc / tiếp điểm', 'encoder': 'encoder',
            'van': 'cuộn van', 'van_role': 'van qua rơ-le trung gian', 'role': 'rơ-le trung gian', 'contactor': 'contactor / motor', 'den': 'đèn báo',
            'coi': 'còi', 'xung': 'driver step/servo (xung)', 'tai': 'tải'}


def doc_io(thu_muc, io=None):
    p = io or os.path.join(thu_muc, 'io.csv')
    rows = []
    for r in csv.DictReader(pc.doc_file(p).splitlines()):
        r = {(k or '').strip().lower().lstrip('\ufeff'): (v or '').strip() for k, v in r.items()}
        if r.get('dia_chi') and re.match(r'^[XY]\d+$', r['dia_chi'].upper()):
            rows.append(r)
    return rows


def doc_dac_ta(thu_muc):
    p = os.path.join(thu_muc, 'DAC-TA.md')
    if not os.path.isfile(p):
        return {}
    import dac_ta
    return dac_ta.DacTa(thu_muc).thong_tin


# ---------------------------------------------------------------- nội dung
def day_vao(loai, nc, kieu_vao, hang):
    """Cách nối một ngõ vào. kieu_vao: npn | pnp."""
    nc_s = ' (tiếp điểm thường đóng NC)' if nc else ' (thường hở NO)'
    if kieu_vao == 'npn':
        if loai in ('cb_npn',):
            return 'Nâu → +24V · Xanh dương → 0V · **Đen → chân X**'
        if loai == 'cb_pnp':
            return '**KHÔNG DÙNG ĐƯỢC**: ngõ vào đang là kiểu NPN, cần cảm biến NPN'
        if loai == 'cb_tu':
            return ('Loại 3 dây NPN: như cảm biến NPN. Loại 2 dây: dây nâu → chân X, dây xanh → '
                    + ('COM ngõ vào' if hang == 'xinje' else '0V') + ' (CHƯA CHẮC: đọc tem cảm biến)')
        if loai == 'encoder':
            return 'Theo bảng chân encoder; kênh A/B vào chân đếm tốc độ cao — xem references/xinje-xd.md hoặc mitsubishi-fx3u.md'
        return 'Một đầu → chân X, đầu kia → ' + ('COM ngõ vào' if hang == 'xinje' else '0V') + nc_s
    if loai == 'cb_pnp':
        return 'Nâu → +24V · Xanh dương → 0V · **Đen → chân X**'
    if loai == 'cb_npn':
        return '**KHÔNG DÙNG ĐƯỢC**: ngõ vào đang là kiểu PNP (source), cần cảm biến PNP'
    if loai == 'encoder':
        return 'Theo bảng chân encoder — xem manual'
    return 'Một đầu → chân X, đầu kia → +24V' + nc_s


def day_ra(loai, kieu_ra):
    """Cách nối một ngõ ra."""
    if kieu_ra in ('t', 't_sink'):
        chung = '+24V (nguồn ngoài) → '
        cuoi = ' → chân Y; chân COM của nhóm → 0V'
    elif kieu_ra == 't_source':
        chung = 'Chân Y → '
        cuoi = ' → 0V; chân chung (+V) của nhóm → +24V (nguồn ngoài)'
    elif kieu_ra == 'r':
        chung = 'Nguồn tải (24 VDC hoặc 220 VAC) → chân COM của nhóm; chân Y → '
        cuoi = ' → cực còn lại của nguồn tải'
    else:
        return 'Kiểu ngõ ra chưa rõ: xem manual (CHƯA CHẮC)'
    if loai == 'contactor':
        if kieu_ra == 'r':
            return chung + 'cuộn contactor' + cuoi + ' (cuộn AC: thêm mạch RC song song)'
        return chung + 'cuộn rơ-le trung gian 24 VDC (có diode)' + cuoi + '; tiếp điểm rơ-le đóng cuộn contactor'
    if loai in ('van', 'role'):
        tb = 'cuộn van 24 VDC' if loai == 'van' else 'cuộn rơ-le 24 VDC'
        s = chung + tb + cuoi
        if kieu_ra != 'r':
            s += '. **Diode 1N4007 song song cuộn**, vạch (cathode) về phía +24V'
        else:
            s += '. Cuộn DC: diode song song; cuộn AC: mạch RC'
        return s
    if loai == 'van_role':
        return (chung + 'cuộn rơ-le trung gian 24 VDC' + cuoi + ('. Diode 1N4007 song song cuộn rơ-le' if kieu_ra != 'r' else '')
                + '. Tiếp điểm NO của rơ-le cấp nguồn cho van (van DC: diode song song cuộn van; van AC: mạch RC)')
    if loai == 'xung':
        return 'PUL−/DIR− của driver ← chân Y, PUL+/DIR+ → +24V (driver chỉ nhận 5 V: nối tiếp điện trở theo manual driver)'
    return chung + ('đèn / còi 24 VDC' if loai in ('den', 'coi') else 'tải') + cuoi


# ---------------------------------------------------------------- sơ đồ SVG
def _t(x, y, s, **kw):
    a = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
    return '<text x="%.1f" y="%.1f" %s>%s</text>' % (x, y, a, html.escape(s))


def ve_so_do(vao, ra, mo, kieu_vao, model=''):
    hang_cao = 46
    n = max(len(vao), len(ra), 1)
    top = 90
    H = top + n * hang_cao + 60
    W = 980
    PX, PW = 400, 200                      # khối PLC
    XR = PX + PW + 170                     # mép trái hộp tải
    BUS_P, BUS_0 = 40, 62                  # thanh +24V, 0V bên trái
    RBUS_P, RBUS_0 = W - 40, W - 62        # bên phải
    do, xanh, den = '#dc2626', '#2563eb', '#111827'
    p = ['<svg xmlns="http://www.w3.org/2000/svg" style="width:100%%;max-width:%dpx;height:auto;min-width:640px" viewBox="0 0 %d %d" font-family="Segoe UI, Arial, sans-serif" font-size="12.5" class="so-do">' % (W, W, H)]
    # khối PLC
    p.append('<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>' % (PX, top - 40, PW, n * hang_cao + 70))
    p.append(_t(PX + PW / 2, top - 18, 'PLC %s' % (model or ''), text_anchor='middle', font_weight='700', font_size='14'))
    # thanh nguồn
    for x, mau, nhan in ((BUS_P, do, '+24V'), (BUS_0, xanh, '0V'), (RBUS_P, do, '+24V'), (RBUS_0, xanh, '0V')):
        p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="3"/>' % (x, top - 30, x, H - 30, mau))
        trai = x in (BUS_P, RBUS_0)
        p.append(_t(x + (-4 if trai else 4), top - 36, nhan, text_anchor='end' if trai else 'start', fill=mau, font_weight='700'))
    p.append(_t((BUS_P + BUS_0) / 2, H - 12, 'nguồn cảm biến', text_anchor='middle', fill='#475569', font_size='11'))
    p.append(_t((RBUS_P + RBUS_0) / 2, H - 12, 'nguồn 24V ngoài', text_anchor='middle', fill='#475569', font_size='11'))
    # ngõ vào
    for i, (r, loai, nc) in enumerate(vao):
        y = top + i * hang_cao + 20
        dc = r['dia_chi'].upper()
        p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.6"/>' % (330, y, PX, y, den))
        p.append(_t(PX + 10, y + 4, dc, font_weight='700', font_family='Consolas, monospace'))
        p.append(_t(200, y - 9, (r.get('ten') or '')[:30], text_anchor='middle', fill='#334155', font_size='11.5'))
        if loai in ('cb_npn', 'cb_pnp', 'cb_tu'):
            p.append('<rect x="160" y="%d" width="80" height="22" rx="4" fill="#fff" stroke="#334155"/>' % (y - 2))
            p.append(_t(200, y + 13, 'NPN' if loai == 'cb_npn' else ('PNP' if loai == 'cb_pnp' else 'từ'), text_anchor='middle', font_size='11'))
            p.append('<polyline points="160,%d %d,%d" fill="none" stroke="#92400e" stroke-width="1.4"/>' % (y + 4, BUS_P, y + 4))    # nâu
            p.append('<polyline points="160,%d %d,%d" fill="none" stroke="%s" stroke-width="1.4"/>' % (y + 14, BUS_0, y + 14, xanh))
            p.append('<line x1="240" y1="%d" x2="330" y2="%d" stroke="%s" stroke-width="1.6"/>' % (y + 9, y, den))
            p.append('<circle cx="%d" cy="%d" r="2.5" fill="#92400e"/><circle cx="%d" cy="%d" r="2.5" fill="%s"/>' % (BUS_P, y + 4, BUS_0, y + 14, xanh))
        else:
            # tiếp điểm: nối từ thanh (0V với NPN Xinje/FX sink, +24V với PNP) tới chân X
            bus = BUS_0 if kieu_vao == 'npn' else BUS_P
            mau = xanh if kieu_vao == 'npn' else do
            p.append('<line x1="%d" y1="%d" x2="170" y2="%d" stroke="%s" stroke-width="1.4"/>' % (bus, y, y, mau))
            p.append('<circle cx="%d" cy="%d" r="2.5" fill="%s"/>' % (bus, y, mau))
            p.append('<line x1="170" y1="%d" x2="170" y2="%d" stroke="%s" stroke-width="1.6"/>' % (y - 7, y + 7, den))
            p.append('<line x1="230" y1="%d" x2="230" y2="%d" stroke="%s" stroke-width="1.6"/>' % (y - 7, y + 7, den))
            if nc:
                p.append('<line x1="166" y1="%d" x2="234" y2="%d" stroke="%s" stroke-width="1.4"/>' % (y + 9, y - 9, den))
            p.append(_t(200, y + 20, 'NC' if nc else 'NO', text_anchor='middle', font_size='10.5', fill='#64748b'))
            p.append('<line x1="230" y1="%d" x2="330" y2="%d" stroke="%s" stroke-width="1.6"/>' % (y, y, den))
    # chân chung ngõ vào
    yc = top + len(vao) * hang_cao + 14
    if mo and mo['hang'] == 'xinje':
        p.append(_t(PX + 10, yc + 4, 'COM (vào)', font_weight='700', font_family='Consolas, monospace'))
        p.append('<polyline points="%d,%d %d,%d" fill="none" stroke="%s" stroke-width="1.6"/>' % (PX, yc, BUS_0, yc, xanh))
    elif mo and mo['hang'] in ('fx3u', 'kw3u'):
        p.append(_t(PX + 10, yc + 4, 'S/S', font_weight='700', font_family='Consolas, monospace'))
        bus = BUS_P if kieu_vao == 'npn' else BUS_0
        p.append('<polyline points="%d,%d %d,%d" fill="none" stroke="%s" stroke-width="1.6"/>' % (PX, yc, bus, yc, do if kieu_vao == 'npn' else xanh))
    # ngõ ra
    kr = mo['ra'] if mo else None
    for i, (r, loai, _) in enumerate(ra):
        y = top + i * hang_cao + 20
        dc = r['dia_chi'].upper()
        p.append(_t(PX + PW - 10, y + 4, dc, text_anchor='end', font_weight='700', font_family='Consolas, monospace'))
        p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.6"/>' % (PX + PW, y, XR, y, den))
        ten_tai = {'van': 'VAN', 'van_role': 'K→VAN', 'role': 'K', 'contactor': 'K→KM', 'den': 'ĐÈN', 'coi': 'CÒI', 'xung': 'DRIVER'}.get(loai, 'TẢI')
        p.append('<rect x="%d" y="%d" width="86" height="24" rx="4" fill="#fff7ed" stroke="#9a3412"/>' % (XR, y - 12))
        p.append(_t(XR + 43, y + 4, ten_tai, text_anchor='middle', font_size='11', font_weight='700', fill='#9a3412'))
        p.append(_t((PX + PW + XR) / 2, y - 9, (r.get('ten') or '')[:26], text_anchor='middle', fill='#334155', font_size='11.5'))
        bus = RBUS_P if kr in ('t', 't_sink', 'r', None) else RBUS_0
        mau = do if bus == RBUS_P else xanh
        p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.4"/>' % (XR + 86, y, bus, y, mau))
        p.append('<circle cx="%d" cy="%d" r="2.5" fill="%s"/>' % (bus, y, mau))
        if loai in ('van', 'van_role', 'role', 'contactor') and kr != 'r':
            p.append(_t(XR + 43, y + 24, 'diode ‖', text_anchor='middle', font_size='10.5', fill='#9a3412'))
    yc = top + len(ra) * hang_cao + 14
    if kr in ('t', 't_sink'):
        p.append(_t(PX + PW - 10, yc + 4, 'COM (ra)', text_anchor='end', font_weight='700', font_family='Consolas, monospace'))
        p.append('<polyline points="%d,%d %d,%d" fill="none" stroke="%s" stroke-width="1.6"/>' % (PX + PW, yc, RBUS_0, yc, xanh))
    elif kr == 't_source':
        p.append(_t(PX + PW - 10, yc + 4, '+V (chung ra)', text_anchor='end', font_weight='700', font_family='Consolas, monospace'))
        p.append('<polyline points="%d,%d %d,%d" fill="none" stroke="%s" stroke-width="1.6"/>' % (PX + PW, yc, RBUS_P, yc, do))
    elif kr == 'r':
        p.append(_t(PX + PW - 10, yc + 4, 'COM (ra)', text_anchor='end', font_weight='700', font_family='Consolas, monospace'))
        p.append('<polyline points="%d,%d %d,%d" fill="none" stroke="%s" stroke-width="1.6"/>' % (PX + PW, yc, RBUS_0, yc, xanh))
        p.append(_t(PX + PW + 20, yc + 18, '(ngõ ra rơ-le: COM nối theo nguồn tải)', font_size='11', fill='#64748b'))
    p.append('</svg>')
    return ('<div style="overflow-x:auto;border:1px solid #e5e7eb;border-radius:8px;background:#fff;padding:6px">%s</div>'
            '<div class="chu-thich">Sơ đồ NGUYÊN LÝ từng điểm (không phải vị trí chân thật trên PLC). Đỏ = +24V, xanh = 0V, nâu = dây nâu cảm biến. '
            'Thứ tự chân thật: xem nhãn in trên PLC.</div>' % ''.join(p))


# ---------------------------------------------------------------- tạo tài liệu
def tao(thu_muc, model=None, plc_id=None, ghi_de=False, io=None):
    tt = doc_dac_ta(thu_muc)
    model = model or tt.get('PLC', '')
    model = re.sub(r'^(Xinje|Mitsubishi)\s+', '', model, flags=re.I).strip()
    plc_id = plc_id or tt.get('Hồ sơ PLC của bộ', '') or ('xinje-xd' if model.upper().startswith('X') else 'mitsubishi-fx3u')
    mo = phan_tich_model(model, plc_id)
    io = doc_io(thu_muc, io)
    vao = [(r, *phan_loai(r)) for r in io if r['dia_chi'].upper().startswith('X')]
    ra = [(r, *phan_loai(r)) for r in io if r['dia_chi'].upper().startswith('Y')]
    canh = list(mo['ghi'])
    # kiểu ngõ vào
    co_npn = any(l == 'cb_npn' for _, l, _ in vao)
    co_pnp = any(l == 'cb_pnp' for _, l, _ in vao)
    if mo['vao'] == 'chon':
        if co_npn and co_pnp:
            canh.append('Có cả cảm biến NPN và PNP: FX3U chọn sink/source CHUNG cho mọi ngõ vào bằng chân S/S — phải đổi về cùng một loại.')
        kieu_vao = 'pnp' if co_pnp and not co_npn else 'npn'
    else:
        kieu_vao = mo['vao'] or 'npn'
        if kieu_vao == 'npn' and co_pnp:
            canh.append('Có cảm biến PNP nhưng PLC ngõ vào NPN: phải đổi sang cảm biến NPN.')
        if kieu_vao == 'pnp' and co_npn:
            canh.append('Có cảm biến NPN nhưng PLC ngõ vào PNP: phải đổi sang cảm biến PNP.')
    if mo['ra'] == 'rt':
        canh.append('Model ngõ ra hỗn hợp rơ-le / transistor: chân nào là transistor phải xem manual — CHƯA CHẮC.')
    so = SO_LIEU.get(mo['hang'] if mo['hang'] != 'kw3u' else 'fx3u')
    ten_vao = {'npn': 'NPN (sink)', 'pnp': 'PNP (source)'}[kieu_vao]
    ten_ra = {'t': 'transistor NPN (tải nối +24V → tải → Y)', 't_sink': 'transistor sink (tải nối +24V → tải → Y)',
              't_source': 'transistor source (Y → tải → 0V)', 'r': 'rơ-le', 'ssr': 'triac (SSR), chỉ tải AC', 'rt': 'hỗn hợp', None: 'CHƯA RÕ'}[mo['ra']]
    so_cb = sum(1 for _, l, _ in vao if l in ('cb_npn', 'cb_pnp', 'cb_tu'))
    so_cuon = sum(1 for _, l, _ in ra if l in ('van', 'role', 'contactor')) + 2 * sum(1 for _, l, _ in ra if l == 'van_role')

    md = ['# HƯỚNG DẪN ĐẤU DÂY — %s' % (tt.get('Tên máy') or os.path.basename(os.path.abspath(thu_muc))), '',
          '> PLC: **%s** · Ngõ vào: **%s** · Ngõ ra: **%s**' % (model or 'CHƯA GHI MODEL', ten_vao, ten_ra),
          '> **Luôn ngắt điện khi đấu dây.** Thứ tự chân thật: đối chiếu **nhãn in trên PLC**.',
          '> Số liệu theo: %s (xem references/kien-thuc-da-kiem.md).' % (so['nguon'] if so else 'manual đi kèm máy'), '']
    if canh:
        md += ['## Cần xử lý trước khi đấu', ''] + ['- **%s**' % c for c in canh] + ['']
    md += ['## 1. Nguồn', '']
    if mo['hang'] == 'xinje':
        md += ['- PLC đuôi **-E** dùng nguồn **220 VAC**: đấu qua **CB 2 cực**, nối dây đất vào chân **FG** và vỏ tủ.' if mo['nguon_ac']
               else '- Nguồn PLC: xem đuôi model và nhãn (AC hay DC).']
    elif mo['hang'] in ('fx3u', 'kw3u'):
        md += ['- Đuôi **/ES** dùng nguồn **AC**, đuôi **/DS** dùng nguồn **24 VDC** (FX-HW tr.50). Đấu qua CB 2 cực, có tiếp địa.']
    if so and mo['so_diem']:
        md += ['- Chân **24V / 0V trên PLC là nguồn RA cho cảm biến**, tối đa **%d mA**. **Không** nối nguồn 24 V bên ngoài vào hai chân này.'
               % so['nguon_cb_ma'](mo['so_diem']),
               '  - Máy này có %d cảm biến: cộng dòng tiêu thụ ghi trên tem từng cảm biến, phải nhỏ hơn %d mA.' % (so_cb, so['nguon_cb_ma'](mo['so_diem']))]
    md += ['- Ngõ ra (van, đèn, rơ-le…) dùng **bộ nguồn 24 VDC riêng**. Dòng nguồn ≥ tổng dòng các tải bật cùng lúc, cộng thêm khoảng 30 % dự phòng.',
           '- Có màn HMI 24 VDC thì cấp từ bộ nguồn riêng này, không lấy từ chân 24V của PLC.', '']
    md += ['## 2. Sơ đồ đấu dây', '', '<!-- chen:so-do -->', '']
    md += ['## 3. Ngõ vào', '']
    if mo['hang'] in ('fx3u', 'kw3u'):
        md += ['- Ngõ vào chọn kiểu bằng chân **S/S** (FX-HW tr.180): cảm biến NPN → **S/S nối +24V** (sink); cảm biến PNP → **S/S nối 0V** (source). '
               'Máy này dùng: **%s**.' % ('S/S → +24V' if kieu_vao == 'npn' else 'S/S → 0V'), '']
    elif mo['hang'] == 'xinje' and kieu_vao == 'npn':
        md += ['- PLC ngõ vào NPN: chân **COM của hàng ngõ vào → 0V**. Tiếp điểm nối giữa chân X và COM.', '']
    md += ['| Chân | Thiết bị | Loại | Cách nối |', '|---|---|---|---|']
    for r, loai, nc in vao:
        md.append('| **%s** | %s | %s%s | %s |' % (r['dia_chi'].upper(), r.get('ten', ''), TEN_LOAI[loai], ', NC' if nc else '',
                                                 day_vao(loai, nc, kieu_vao, mo['hang'])))
    md += ['', '## 4. Ngõ ra', '']
    if so:
        if mo['ra'] in ('t', 't_sink', 't_source'):
            md += ['- Ngõ ra transistor: **5–30 VDC**, %s. **Không đóng cắt được 220 VAC** → dùng rơ-le trung gian.' % so['tr_a']]
        elif mo['ra'] == 'r':
            md += ['- Ngõ ra rơ-le: %s.' % so['rl']]
    md += ['- Tải cảm DC (cuộn van, cuộn rơ-le): **diode song song cuộn** (chịu áp ngược 5–10 lần áp tải). Tải cảm AC: **mạch RC** (≈ 0,1 µF + 100–200 Ω). (XD-HW tr.130)', '',
           '| Chân | Thiết bị | Loại | Cách nối |', '|---|---|---|---|']
    for r, loai, _ in ra:
        md.append('| **%s** | %s | %s | %s |' % (r['dia_chi'].upper(), r.get('ten', ''), TEN_LOAI[loai], day_ra(loai, mo['ra'])))
    dk = [r for r, _, _ in vao if 'dung_khan' in r.get('vai_tro', '')]
    md += ['', '## 5. Dừng khẩn — đi dây cứng', '',
           '- Nút dừng khẩn phải **cắt trực tiếp nguồn của cơ cấu nguy hiểm** (dây +24V cấp cho van / cuộn contactor), không chỉ báo cho PLC.',
           '- Dùng nút nấm có **2 tiếp điểm NC**: một tiếp điểm cắt nguồn cơ cấu, một tiếp điểm đưa về PLC (%s) để PLC biết và báo lỗi.'
           % (', '.join(r['dia_chi'].upper() for r in dk) if dk else 'chưa có ngõ vào dừng khẩn trong io.csv!'),
           '- Nhả dừng khẩn: máy phải đứng yên, chờ Reset và Start (chương trình đã làm, xem DAC-TA.md mục 7).', '',
           '## 6. Kiểm tra sau khi đấu (chưa cấp khí / động lực)', '',
           '1. [ ] Chưa cấp điện: đo thông mạch theo bảng trên, không chạm chập +24V với 0V.',
           '2. [ ] Cấp điện PLC: tác động từng nút / cảm biến → **đèn LED ngõ vào đúng chân** sáng.',
           '3. [ ] Dừng khẩn: nhấn → đèn LED ngõ vào dừng khẩn **tắt** (NC).',
           '4. [ ] Ép từng ngõ ra (XDPPro: Free Monitor; GX Works2: Device test) → đúng cơ cấu tác động.',
           '5. [ ] Đo nguồn 24 V khi mọi tải bật: không sụt quá 10 %.', '',
           '## 7. Ghi chú', '', '- Bản này tạo tự động từ `io.csv` và model PLC. AI đã đọc lại và sửa theo thiết bị thật của khách trước khi giao.',
           '- Mục nào ghi **CHƯA CHẮC**: đối chiếu manual / nhãn thiết bị trước khi đấu.', '']
    # vật tư
    dem = {}
    for _, l, nc in vao:
        dem[l] = dem.get(l, 0) + 1
    vt = ['# DANH SÁCH VẬT TƯ — %s' % (tt.get('Tên máy') or os.path.basename(os.path.abspath(thu_muc))), '',
          '> Tạo tự động từ `io.csv`. **AI kiểm lại với mục 3 (Thiết bị) của DAC-TA.md** và hỏi khách những gì đã có sẵn.', '',
          '| # | Vật tư | Quy cách | SL | Ghi chú |', '|---|---|---|---|---|']
    hang = [('PLC', model or '<model>', 1, 'đúng model trong đặc tả'),
            ('Bộ nguồn 24 VDC', '≥ tổng dòng tải × 1,3', 1, 'cho ngõ ra, HMI'),
            ('CB 2 cực', 'theo dòng tủ', 1, 'cắt cả L và N'),
            ('Cầu chì / CB nhỏ cho mạch 24 V', '', 1, '')]
    la_ro_le_nhiet = lambda r: 'rơ-le nhiệt' in (r.get('ten', '') + r.get('ghi_chu', '')).lower()  # noqa: E731
    nut = sum(1 for r, l, _ in vao if l == 'tiep_diem' and 'dung_khan' not in r.get('vai_tro', '') and not la_ro_le_nhiet(r))
    if nut:
        hang.append(('Nút nhấn / công tắc', 'NO hoặc NC theo bảng ngõ vào', nut, ''))
    rn = sum(1 for r, _, _ in vao if la_ro_le_nhiet(r))
    if rn:
        hang.append(('Rơ-le nhiệt motor', 'theo dòng định mức motor, tiếp điểm NC 95-96', rn, 'lắp sau contactor'))
    if dk:
        hang.append(('Nút dừng khẩn', 'nấm đỏ, tự giữ, **2 tiếp điểm NC**', len(dk), 'một cắt nguồn cơ cấu, một về PLC'))
    for l, ten in (('cb_npn', 'Cảm biến NPN 3 dây'), ('cb_pnp', 'Cảm biến PNP 3 dây'), ('cb_tu', 'Cảm biến từ xi lanh')):
        if dem.get(l):
            hang.append((ten, '24 VDC', dem[l], 'xem loại cụ thể ở DAC-TA mục 3'))
    so_role = sum(1 for r, l, _ in ra if l in ('role', 'contactor', 'van_role'))
    if so_role:
        hang.append(('Rơ-le trung gian + đế', 'cuộn 24 VDC', so_role, ''))
    if so_cuon and mo['ra'] != 'r':
        hang.append(('Diode 1N4007', '', so_cuon, 'song song mỗi cuộn DC (cuộn rơ-le và cuộn van DC)'))
    for l, ten in (('van', 'Van điện từ'), ('den', 'Đèn báo'), ('coi', 'Còi'), ('contactor', 'Contactor')):
        k = sum(1 for _, x, _ in ra if x == l or (l == 'van' and x == 'van_role'))
        if k:
            hang.append((ten, 'theo DAC-TA mục 3', k, ''))
    hang += [('Dây tín hiệu', '0,5–0,75 mm²', '—', 'theo thực tế'), ('Cầu đấu, ray DIN, máng dây', '', '—', 'theo tủ')]
    for i, (a, b, c, d) in enumerate(hang, 1):
        vt.append('| %d | %s | %s | %s | %s |' % (i, a, b, c, d))
    vt.append('')
    ra_file = {}
    for ten, nd in (('DAU-DAY.md', '\n'.join(md)), ('VAT-TU.md', '\n'.join(vt))):
        p = os.path.join(thu_muc, ten)
        if os.path.exists(p) and not ghi_de:
            ra_file[ten] = 'đã có, giữ nguyên (thêm --ghi-de để tạo lại)'
            continue
        with open(p, 'w', encoding='utf-8') as f:
            f.write(nd)
        ra_file[ten] = 'tạo mới'
    # trang HTML có sơ đồ (luôn tạo lại từ DAU-DAY.md hiện có)
    import trang_html as th
    th.chuyen_file(os.path.join(thu_muc, 'DAU-DAY.md'), chen={'so-do': ve_so_do(vao, ra, mo, kieu_vao, model)})
    ra_file['DAU-DAY.html'] = 'tạo lại'
    return ra_file, canh


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Hồ sơ phần cứng: đấu dây, sơ đồ, vật tư.')
    ap.add_argument('thu_muc')
    ap.add_argument('--model')
    ap.add_argument('--plc')
    ap.add_argument('--ghi-de', action='store_true')
    ap.add_argument('--io', help='bảng I/O (mặc định <thư mục>/io.csv)')
    a = ap.parse_args()
    io = a.io and (a.io if os.path.exists(a.io) else os.path.join(a.thu_muc, a.io))
    if not os.path.isfile(io or os.path.join(a.thu_muc, 'io.csv')):
        print('Không có bảng I/O:', io or os.path.join(a.thu_muc, 'io.csv'))
        return 2
    kq, canh = tao(a.thu_muc, a.model, a.plc, a.ghi_de, io)
    for k, v in kq.items():
        print('%-14s %s' % (k, v))
    for c in canh:
        print('CẦN XỬ LÝ:', c)
    return 0


if __name__ == '__main__':
    sys.exit(main())
