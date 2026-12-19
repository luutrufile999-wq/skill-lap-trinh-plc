# -*- coding: utf-8 -*-
"""PHẦN LÕI DÙNG CHUNG cho giao diện trực quan (báo cáo HTML và bảng điều khiển ảo).

- chon_tin_hieu(): chọn các tín hiệu đáng xem (ngõ vào/ra, nút HMI, thông số, bước máy, timer, counter)
  và đặt tên dễ hiểu từ bảng I/O hoặc ghi chú trong chương trình.
- doc(may, tin_hieu): đọc giá trị hiện tại trên PLC ảo.
- Vet: ghi lại diễn biến (chỉ lưu khi giá trị đổi) để vẽ biểu đồ thời gian.
"""
import os
import re

import plc_core as pc

THU_MUC = os.path.dirname(os.path.abspath(__file__))
GIAO_DIEN = os.path.join(THU_MUC, 'giao_dien')

NHOM = [  # (mã, tên hiện)
    ('vao', 'Ngõ vào (X)'),
    ('ra', 'Ngõ ra (Y)'),
    ('hmi', 'Nút / hiển thị HMI'),
    ('tham_so', 'Thông số'),
    ('buoc', 'Bước máy, trạng thái bên trong'),
    ('timer', 'Timer'),
    ('counter', 'Counter'),
    ('thanh_ghi', 'Thanh ghi'),
]
_LENH_SO_SANH = re.compile(r'^(LD|AND|OR)D?[<>=]')
_LENH_GHI_SO = {'MOV', 'DMOV', 'ADD', 'SUB', 'DADD', 'DSUB', 'INC', 'DEC', 'DINC', 'DDEC', 'MUL', 'DIV',
                'DMUL', 'DDIV', 'ZRST', 'FMOV'}


def _ten_tu_ghi_chu(gc, ten):
    """'M20 = máy đang chạy (vùng không giữ…)' -> 'máy đang chạy (vùng không giữ…)'."""
    gc = (gc or '').strip()
    if not gc or gc.startswith('@'):
        return ''
    gc = re.sub(r'@bo-qua\S*', '', gc).strip()
    if re.match(r'^[A-Z]{1,3}\d+\s*[–\-~]', gc):      # "T0–T199: đơn vị…" là chú thích vùng, không phải tên
        return ''
    m = re.match(r'^%s\s*[=:]\s*(.+)$' % re.escape(ten), gc, re.I)
    if m:
        return m.group(1).strip()
    return gc


def _ngan(s, n=60):
    s = re.sub(r'\s+', ' ', s or '').strip()
    return s if len(s) <= n else s[:n - 1].rstrip() + '…'


class TinHieu:
    __slots__ = ('ten', 'nhan', 'nhom', 'kieu', 'th', 'w', 'vai_tro', 'ghi_chu', 'dat', 'don_vi', 'giu', 'kieu_nut')

    def __init__(self, ten, th, nhom, kieu):
        self.ten = ten            # tên địa chỉ chuẩn, ví dụ X0, HD0, T200
        self.nhan = ''            # tên dễ hiểu
        self.nhom = nhom
        self.kieu = kieu          # bit | so | timer | counter
        self.th = th
        self.w = 16
        self.vai_tro = set()
        self.ghi_chu = ''
        self.dat = None           # toán hạng giá trị đặt (timer/counter)
        self.don_vi = None        # ms mỗi đơn vị (timer)
        self.giu = False          # vùng giữ khi mất điện
        self.kieu_nut = None      # nhan | giu | nc (cho ngõ vào và nút HMI)

    def mo_ta(self):
        return {'ten': self.ten, 'nhan': self.nhan, 'nhom': self.nhom, 'kieu': self.kieu, 'w': self.w,
                'vai_tro': sorted(self.vai_tro), 'ghi_chu': self.ghi_chu, 'giu': self.giu,
                'kieu_nut': self.kieu_nut, 'don_vi': self.don_vi}


def _kieu_nut(r_ten, ghi_chu, vai_tro):
    s = (r_ten + ' ' + ghi_chu).lower()
    if 'nc' in vai_tro or 'dung_khan' in vai_tro:
        return 'nc'
    if re.search(r'\bnút\b|\bnut\b|nhấn|bấm|start|stop|reset', s) and 'công tắc' not in s and 'cong tac' not in s:
        return 'nhan'
    return 'giu'


def chon_tin_hieu(hs, ds, io=None, van_ban='', toi_da_noi_bo=40):
    """Trả về danh sách TinHieu, theo thứ tự nhóm rồi địa chỉ."""
    io = io or []
    theo_ten = {}
    thu_tu = []

    def them(th, nhom, kieu):
        ten = th.ten()
        if ten in theo_ten:
            return theo_ten[ten]
        t = TinHieu(ten, th, nhom, kieu)
        try:
            t.giu = bool(hs.la_giu(th.pre, th.n))
        except Exception:
            t.giu = False
        theo_ten[ten] = t
        thu_tu.append(t)
        return t

    def kieu_cua(th):
        k = hs.thiet_bi.get(th.pre, {}).get('kieu')
        if th.loai == 'bitw':
            return 'bit'
        if k in ('timer', 'counter'):
            return k
        if k == 'bit':
            return 'bit'
        return 'so'

    # 1. bảng I/O: tên do khách đặt, ưu tiên cao nhất
    for r in io:
        th = r['_th']
        if th.loai not in ('tb', 'bitw'):
            continue
        k = kieu_cua(th)
        loai = r.get('loai', '')
        if th.pre == 'X':
            nhom = 'vao'
        elif th.pre == 'Y':
            nhom = 'ra'
        elif k in ('timer', 'counter'):
            nhom = k
        elif loai in ('hmi',):
            nhom = 'hmi'
        elif loai == 'tham_so':
            nhom = 'tham_so'
        elif k == 'bit':
            nhom = 'buoc'
        else:
            nhom = 'thanh_ghi'
        t = them(th, nhom, k)
        t.nhan = r.get('ten', '')
        t.ghi_chu = r.get('ghi_chu', '')
        t.vai_tro = set(r.get('vai_tro') or ())
        if '32bit' in t.vai_tro:
            t.w = 32
        if nhom == 'vao' or (nhom == 'hmi' and k == 'bit'):
            t.kieu_nut = _kieu_nut(t.nhan, t.ghi_chu, t.vai_tro)

    # 2. chương trình: ngõ vào/ra, timer, counter, bit có ghi chú, thanh ghi bước
    noi_bo = 0
    gc_dau_mach = ''
    for l in ds:
        s = pc.sim_cua(l)
        if s in pc.LOAD:
            gc_dau_mach = _ten_tu_ghi_chu(l.ghi_chu, '') if l.ghi_chu else ''
        for i, th in enumerate(l.th):
            if th.loai not in ('tb', 'bitw'):
                continue
            if hs.la_he_thong(th.pre, th.n) if th.n is not None else False:
                continue
            k = kieu_cua(th)
            ten = th.ten()
            if th.pre in ('X', 'Y') and th.loai == 'tb':
                t = them(th, 'vao' if th.pre == 'X' else 'ra', 'bit')
                if t.nhom == 'vao' and not t.kieu_nut:
                    t.kieu_nut = 'giu'
                if not t.nhan and l.ghi_chu and th.pre == 'Y' and l.ma in ('OUT', 'SET', 'RST'):
                    t.nhan = _ngan(_ten_tu_ghi_chu(l.ghi_chu, ten))
                continue
            if k in ('timer', 'counter') and i == 0 and s in ('out', 'tmr', 'tmr_a', 'cnt', 'cnt_d'):
                t = them(th, k, k)
                if len(l.th) > 1:
                    t.dat = l.th[1]
                if k == 'timer':
                    if s in ('tmr', 'tmr_a') and len(l.th) > 2 and l.th[2].loai == 'hang':
                        t.don_vi = int(l.th[2].val)
                    elif s == 'out':
                        t.don_vi = hs.don_vi_timer_fx(th.n)[0]
                if l.ma.startswith('D') and k == 'counter':
                    t.w = 32
                if not t.nhan:
                    t.nhan = _ngan(_ten_tu_ghi_chu(l.ghi_chu, ten) or gc_dau_mach)
                continue
            if ten in theo_ten:
                t = theo_ten[ten]
                if not t.nhan and l.ghi_chu and i == len(l.th) - 1:
                    t.nhan = _ngan(_ten_tu_ghi_chu(l.ghi_chu, ten))
                continue
            if noi_bo >= toi_da_noi_bo:
                continue
            # bit bên trong: chỉ lấy khi có ghi chú đặt tên (ở lệnh OUT/SET/RST)
            if k == 'bit' and l.ma in ('OUT', 'SET', 'RST') and i == 0 and l.ghi_chu:
                nhan = _ten_tu_ghi_chu(l.ghi_chu, ten)
                if nhan:
                    t = them(th, 'buoc', 'bit')
                    t.nhan = _ngan(nhan)
                    noi_bo += 1
            # thanh ghi bước: được so sánh với hằng số (LD= D300 K1)
            elif k == 'so' and _LENH_SO_SANH.match(l.ma) and i == 0 and len(l.th) > 1 and l.th[1].loai == 'hang':
                t = them(th, 'buoc', 'so')
                if l.ma.startswith(('LDD', 'ANDD', 'ORD')) or l.ma.startswith('D'):
                    t.w = 32
                noi_bo += 1
            elif k == 'so' and l.ma in _LENH_GHI_SO and i == len(l.th) - 1 and l.ghi_chu:
                nhan = _ten_tu_ghi_chu(l.ghi_chu, ten)
                if nhan and re.search(re.escape(ten), l.ghi_chu, re.I):
                    t = them(th, 'thanh_ghi', 'so')
                    t.nhan = _ngan(nhan)
                    noi_bo += 1
    # 3. bit / thanh ghi chương trình CHỈ ĐỌC, không ghi ở đâu: thường là nút HMI và thông số nhập từ HMI.
    #    Thêm vào để bảng điều khiển bấm / nhập được, kể cả khi chưa có bảng I/O.
    try:
        import kiem_tra as kt
        k = kt.KiemTra(hs, ds, io)
        k.thu_thap()
        them_bit = them_so = 0
        for (pre, n) in sorted(k.doc, key=lambda x: (x[0], x[1])):
            if (pre, n) in k.ghi or pre in ('X', 'Y', 'S', 'HS') or hs.la_he_thong(pre, n):
                continue
            kieu = hs.thiet_bi.get(pre, {}).get('kieu')
            th = pc.phan_tich_th(pc.ten_tb(pre, n), hs)
            if th.loai != 'tb' or th.ten() in theo_ten:
                continue
            if kieu == 'bit' and them_bit < 24:
                t = them(th, 'hmi', 'bit')
                t.kieu_nut = 'giu' if pre.startswith('H') else 'nhan'     # bit giữ (HM…) thường là công tắc chọn chế độ
                t.ghi_chu = 'chương trình chỉ đọc, không ghi: có thể là nút HMI'
                them_bit += 1
            elif kieu == 'word' and them_so < 16:
                t = them(th, 'tham_so', 'so')
                t.ghi_chu = 'chương trình chỉ đọc, không ghi: có thể là thông số nhập từ HMI'
                them_so += 1
    except Exception:
        pass
    # bước máy chưa có tên: lấy từ ghi chú dạng "D300 = số bước" ở đầu file
    dau = ' '.join(l.ghi_chu for l in ds[:40] if l.ghi_chu) + ' ' + ' '.join(
        x.split(';', 1)[1] for x in (van_ban or '').splitlines()[:40] if ';' in x)
    for t in thu_tu:
        if not t.nhan:
            m = re.search(r'\b%s\s*=\s*([^,;)]+)' % re.escape(t.ten), dau)
            if m:
                t.nhan = _ngan(m.group(1))
    thu_nhom = {m: i for i, (m, _) in enumerate(NHOM)}
    thu_tu.sort(key=lambda t: (thu_nhom.get(t.nhom, 99), t.th.pre or '', t.th.n or 0, t.th.bit or 0))
    return thu_tu


def doc(may, t):
    """Giá trị hiện tại: bit -> 0/1; số -> int/float; timer/counter -> [tiếp điểm, giá trị, đặt]."""
    try:
        if t.kieu == 'bit':
            return int(may.doc_bit(t.th))
        if t.kieu in ('timer', 'counter'):
            key = may._key(t.th)
            gt = may._gia_tri(*key)
            dat = None
            if t.dat is not None:
                dat = may.doc_so(t.dat, 32 if t.w == 32 else 16)
            return [int(may.doc_bit(t.th)), int(gt), dat]
        v = may.doc_so(t.th, t.w)
        return round(v, 4) if isinstance(v, float) else int(v)
    except Exception:
        return None


def don_vi_timer(may, t):
    if t.kieu != 'timer':
        return None
    try:
        return may.tdv.get(may._key(t.th)) or t.don_vi or 100
    except Exception:
        return t.don_vi or 100


class Vet:
    """Ghi diễn biến các tín hiệu, chỉ lưu khi đổi. du_lieu[ten] = [[t, v], ...]."""

    def __init__(self, ds_tin_hieu, toi_da_moi_tin_hieu=20000):
        self.ds = ds_tin_hieu
        self.du_lieu = {t.ten: [] for t in ds_tin_hieu}
        self.cuoi = {}
        self.toi_da = toi_da_moi_tin_hieu
        self.bi_cat = set()

    def ghi(self, may, t_ms=None):
        t_ms = may.t if t_ms is None else t_ms
        doi = []
        for th in self.ds:
            v = doc(may, th)
            if self.cuoi.get(th.ten, '§') != v:
                self.cuoi[th.ten] = v
                d = self.du_lieu[th.ten]
                if len(d) < self.toi_da:
                    d.append([t_ms, v])
                else:
                    self.bi_cat.add(th.ten)
                doi.append((th, v))
        return doi


def danh_sach_lenh(ds, kq_kiem=None):
    """Chương trình để hiện: [{dong, goc, muc}] với muc = mức lỗi nặng nhất ở dòng đó."""
    muc = {}
    thu = {'LOI': 0, 'CANH_BAO': 1, 'GOI_Y': 2}
    for r in kq_kiem or []:
        if r['dong'] and (r['dong'] not in muc or thu[r['muc']] < thu[muc[r['dong']]]):
            muc[r['dong']] = r['muc']
    return muc


def doc_tai_san(ten):
    with open(os.path.join(GIAO_DIEN, ten), encoding='utf-8') as f:
        return f.read()
