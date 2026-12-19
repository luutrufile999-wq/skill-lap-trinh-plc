# -*- coding: utf-8 -*-
"""MÔ PHỎNG chương trình PLC theo vòng quét và CHẠY KỊCH BẢN THỬ để kiểm LOGIC.

Cách dùng:
    python mo_phong.py <chuong-trinh.txt> --plc xinje-xd --kb kich-ban.kb
    python mo_phong.py <chuong-trinh.txt> --plc mitsubishi-fx3u --kb kich-ban.kb --vet "Y0 Y1 M0 D2000"
    python mo_phong.py <chuong-trinh.txt> --plc xinje-xd --chay 3s --dat "X2=1 X7=1" --vet "Y0 M0"

File kịch bản (.kb), mỗi dòng một lệnh, '#' là ghi chú:
    QUET 10ms                         # thời gian một vòng quét (mặc định 10 ms)
    NHAN_MS 200ms                     # NHAN giữ nút bao lâu (mặc định 200 ms)
    DAT X2=1 X7=1                     # (trước KICH_BAN đầu tiên) đặt sẵn cho MỌI kịch bản
    MO_HINH Y1=1 -> 500ms -> X6=1 X5=0   # mô hình máy: Y1 ON đủ 500 ms thì X6=1, X5=0
    MO_HINH Y1=0 -> 500ms -> X6=0 X5=1

    KICH_BAN Chạy bình thường, đủ 3 sản phẩm thì dừng
    DAT HD0=3                         # ghi thanh ghi / bit / ngõ vào (ngõ vào X giữ nguyên tới khi đổi)
    NHAN X0                           # bấm rồi nhả nút X0 (giữ NHAN_MS)
    NHAN M20 1s                       # bấm nút HMI M20 giữ 1 s
    CHO 2s                            # cho PLC chạy 2 s
    KIEM Y0=1 M0=1                    # kiểm ngay lúc này
    CHO_DEN Y1=1 TOI_DA 5s            # chạy tới khi đúng; quá 5 s là KHÔNG ĐẠT
    KIEM_SUOT 3s Y4=0                 # trong 3 s tới, Y4 phải luôn = 0
    MAT_DIEN                          # tắt nguồn rồi bật lại (vùng giữ còn, vùng thường mất)
    TAT_MO_HINH / BAT_MO_HINH         # tạm tắt / bật mô hình máy (để giả lập kẹt, hỏng cảm biến)

    Điều kiện: = <> != > < >= <= ; số 32 bit thêm :d (HSD0:d>=400), số thực thêm :f.
    Timer/counter: C100=1 là TIẾP ĐIỂM; giá trị đang đếm viết C100:v=3 (FX) hoặc CD0=3 / HCD0=3 (Xinje).
    Thời gian: 500ms, 2s, 1.5s, 1phut.

Mã thoát: 0 = mọi kịch bản ĐẠT, 1 = có kịch bản KHÔNG ĐẠT, 2 = lỗi file.
Giới hạn: lệnh xung, Modbus, PID, đếm tốc độ cao chỉ mô phỏng gần đúng (xem báo cáo).
"""
import argparse
import math
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plc_core as pc  # noqa: E402


class LoiMoPhong(Exception):
    pass


def _s16(v):
    v = int(v) & 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def _s32(v):
    v = int(v) & 0xFFFFFFFF
    return v - 0x100000000 if v & 0x80000000 else v


def _f2w(f):
    u = struct.unpack('<I', struct.pack('<f', float(f)))[0]
    return _s16(u & 0xFFFF), _s16(u >> 16)


def _w2f(lo, hi):
    u = (lo & 0xFFFF) | ((hi & 0xFFFF) << 16)
    return struct.unpack('<f', struct.pack('<I', u))[0]


class MayAo:
    """PLC ảo chạy theo vòng quét."""

    def __init__(self, hs, ds, quet_ms=10):
        self.hs = hs
        self.ds = ds
        self.quet_ms = quet_ms
        self.nhan = {}
        for i, l in enumerate(ds):
            if l.ma == 'NHAN':
                self.nhan[l.ops[0].upper()] = i
        # Bản xuất GX Works2 nhiều program file: mỗi file kết thúc bằng END, chạy nối tiếp nhau.
        self.end_cuoi = max([i for i, l in enumerate(ds) if l.ma == 'END'] or [len(ds)])
        self.canh_bao = {}          # thông báo -> số lần
        self.su_kien = []           # (t, chuỗi) các sự việc đáng chú ý
        self.bat_nguon(lan_dau=True)

    # ------------------------------------------------------------ nguồn
    def bat_nguon(self, lan_dau=False):
        hs = self.hs
        if lan_dau:
            self.b, self.w, self.tms, self.tdv, self.cur = {}, {}, {}, {}, {}
            self.t = 0
            self.vao = {}
        else:
            giu = lambda k: hs.la_giu(k[0], k[1])  # noqa: E731
            self.b = {k: v for k, v in self.b.items() if giu(k) and k[0] not in ('X', 'Y')}
            self.w = {k: v for k, v in self.w.items() if giu(k)}
            self.tms = {k: v for k, v in self.tms.items() if giu(k)}
            self.cur = {k: v for k, v in self.cur.items() if giu(k)}
        self.nho = {}
        self.cnt_prev = {}
        self.stl_prev = set()
        self.truc = {}
        self.fx_xong = {}
        self.quet_dau = True
        for y, info in hs.truc.items():
            self.truc[y] = {'pos': self._doc_vi_tri(info), 'ban': False, 'mode': None, 'dich': 0,
                            'f': 0, 'chu': None, 'ghi': None, 'het': 0, 'goc': None}

    def cb(self, msg):
        self.canh_bao[msg] = self.canh_bao.get(msg, 0) + 1

    # ------------------------------------------------------------ địa chỉ
    def _key(self, th):
        n = th.n
        if th.idx is not None:
            n += int(self.doc_so(th.idx))
        return th.pre, n

    def _kieu(self, pre):
        return self.hs.thiet_bi.get(pre, {}).get('kieu')

    def doc_bit_key(self, pre, n):
        k = self._kieu(pre)
        if k in ('bit', 'timer', 'counter'):
            return bool(self.b.get((pre, n), False))
        return False

    def doc_bit(self, th):
        if th.loai == 'bitw':
            pre, n = self._key(th)
            return bool((self.w16(pre, n) >> th.bit) & 1)
        if th.loai == 'tb':
            return self.doc_bit_key(*self._key(th))
        if th.loai == 'hang':
            return bool(th.val)
        return False

    def ghi_bit(self, th, v):
        if th.loai == 'bitw':
            pre, n = self._key(th)
            x = self.w16(pre, n) & 0xFFFF
            x = (x | (1 << th.bit)) if v else (x & ~(1 << th.bit))
            self.set16(pre, n, x)
            return
        pre, n = self._key(th)
        self.b[(pre, n)] = bool(v)

    def w16(self, pre, n):
        tb = self.hs.thiet_bi.get(pre, {})
        if tb.get('gia_tri_cua'):
            return _s16(self._gia_tri(tb['gia_tri_cua'], n))
        if tb.get('kieu') in ('timer', 'counter'):
            return _s16(self._gia_tri(pre, n))
        if tb.get('nhom_bit'):
            v = 0
            for k in range(16):
                if self.b.get((tb['nhom_bit'], n + k)):
                    v |= 1 << k
            return _s16(v)
        if tb.get('kieu') == 'hsc':
            pre = 'HSCD'
        return self.w.get((pre, n), 0)

    def set16(self, pre, n, v):
        tb = self.hs.thiet_bi.get(pre, {})
        if tb.get('gia_tri_cua') or tb.get('kieu') in ('timer', 'counter'):
            goc = tb.get('gia_tri_cua') or pre
            self._dat_gia_tri(goc, n, _s16(v))
            return
        if tb.get('nhom_bit'):
            for k in range(16):
                self.b[(tb['nhom_bit'], n + k)] = bool((int(v) >> k) & 1)
            return
        if tb.get('kieu') == 'hsc':
            pre = 'HSCD'
        self.w[(pre, n)] = _s16(v)

    def _gia_tri(self, pre, n):
        k = self._kieu(pre)
        if k == 'timer':
            dv = self.tdv.get((pre, n), 100)
            return min(32767, int(self.tms.get((pre, n), 0) // dv))
        return self.cur.get((pre, n), 0)

    def _dat_gia_tri(self, pre, n, v):
        if self._kieu(pre) == 'timer':
            self.tms[(pre, n)] = v * self.tdv.get((pre, n), 100)
        else:
            self.cur[(pre, n)] = v

    def doc_so_key(self, pre, n, w=16, f=False):
        tb = self.hs.thiet_bi.get(pre, {})
        if w == 32 and tb.get('kieu') == 'counter':
            return self.cur.get((pre, n), 0)
        if w == 32 and tb.get('kieu') == 'hsc':
            pre = 'HSCD'
        if f:
            return _w2f(self.w16(pre, n), self.w16(pre, n + 1))
        if w == 32:
            return _s32((self.w16(pre, n) & 0xFFFF) | ((self.w16(pre, n + 1) & 0xFFFF) << 16))
        return self.w16(pre, n)

    def ghi_so_key(self, pre, n, v, w=16, f=False):
        tb = self.hs.thiet_bi.get(pre, {})
        if w == 32 and tb.get('kieu') == 'counter':
            self.cur[(pre, n)] = _s32(v)
            return
        if w == 32 and tb.get('kieu') == 'hsc':
            pre = 'HSCD'
        if f:
            lo, hi = _f2w(v)
            self.set16(pre, n, lo)
            self.set16(pre, n + 1, hi)
            return
        if w == 32:
            v = _s32(v)
            self.set16(pre, n, v & 0xFFFF)
            self.set16(pre, n + 1, (v >> 16) & 0xFFFF)
            return
        self.set16(pre, n, v)

    def doc_so(self, th, w=16, f=False):
        if th.loai == 'hang':
            return float(th.val) if f else int(th.val)
        if th.loai == 'kn':
            v = 0
            for k in range(th.kn * 4):
                if self.b.get((th.pre, th.n + k)):
                    v |= 1 << k
            return _s32(v) if th.kn > 4 else _s16(v)
        if th.loai in ('tb',):
            pre, n = self._key(th)
            return self.doc_so_key(pre, n, w, f)
        if th.loai == 'bitw':
            return int(self.doc_bit(th))
        return 0

    def ghi_so(self, th, v, w=16, f=False):
        if th.loai == 'kn':
            for k in range(th.kn * 4):
                self.b[(th.pre, th.n + k)] = bool((int(v) >> k) & 1)
            return
        if th.loai != 'tb':
            return
        pre, n = self._key(th)
        self.ghi_so_key(pre, n, v, w, f)

    # ------------------------------------------------------------ vòng quét
    def _co(self):
        t = self.t
        for ten, kieu in self.hs.co.items():
            th = pc.phan_tich_th(ten, self.hs)
            v = {'luon_on': True, 'luon_off': False, 'quet_dau': self.quet_dau,
                 'khong_quet_dau': not self.quet_dau,
                 'xung_10ms': (t // 5) % 2 == 1, 'xung_100ms': (t // 50) % 2 == 1,
                 'xung_1s': (t // 500) % 2 == 1, 'xung_1phut': (t // 30000) % 2 == 1}.get(kieu)
            if v is not None and th.loai == 'tb':
                self.b[th.key()] = v

    def _doc_vi_tri(self, info):
        th = pc.phan_tich_th(info['vi_tri'], self.hs)
        return self.doc_so_key(th.pre, th.n, 32) if th.loai == 'tb' else 0

    def _truc_cap_nhat(self):
        dt = self.quet_ms / 1000.0
        for y, a in self.truc.items():
            info = self.hs.truc[y]
            r = self._doc_vi_tri(info)
            if a['ghi'] is not None and r != a['ghi']:
                a['pos'] = r              # chương trình vừa ghi vị trí (ví dụ DMOV K0 HSD0)
            if info.get('dung') and self.b.get(pc.phan_tich_th(info['dung'], self.hs).key()) and a['ban']:
                a['ban'] = False
                self.su_kien.append((self.t, '%s dừng bởi cờ %s' % (y, info['dung'])))
            if a['ban']:
                if a['mode'] == 'pos':
                    buoc = abs(a['f']) * dt
                    con = a['dich'] - a['pos']
                    if abs(con) <= buoc:
                        a['pos'] = a['dich']
                        a['ban'] = False
                        self.su_kien.append((self.t, '%s tới vị trí %d' % (y, a['dich'])))
                    else:
                        a['pos'] += buoc if con > 0 else -buoc
                elif a['mode'] == 'vel':
                    a['pos'] += a['f'] * dt
                elif a['mode'] == 'zrn_xj':
                    if self.t >= a['het']:
                        a['pos'] = 0
                        a['ban'] = False
                        self.su_kien.append((self.t, '%s về gốc xong (mô phỏng gần đúng)' % y))
                elif a['mode'] == 'zrn_fx':
                    a['pos'] -= abs(a['f']) * dt
                    if a['goc'] is not None and self.doc_bit(a['goc']):
                        a['pos'] = 0
                        a['ban'] = False
                        self.su_kien.append((self.t, '%s chạm gốc' % y))
            th = pc.phan_tich_th(info['vi_tri'], self.hs)
            v = int(round(a['pos']))
            self.ghi_so_key(th.pre, th.n, v, 32)
            a['ghi'] = v
            bt = pc.phan_tich_th(info['ban'], self.hs)
            self.b[bt.key()] = a['ban']

    def quet(self):
        for k, v in self.vao.items():
            self.b[k] = v
        self._co()
        self._truc_cap_nhat()
        self._chay_chuong_trinh()
        self.quet_dau = False
        self.t += self.quet_ms

    def _chay_chuong_trinh(self):
        ds = self.ds
        hs = self.hs
        N = len(ds)
        p = 0
        acc = None
        khoi = []
        mps = []
        sau_ra = True
        mc = []
        stl = None
        stl_dk = True
        bo_qua = False
        goi = []
        lap = []
        stl_nay = set()
        buoc = 0
        while p < N:
            buoc += 1
            if buoc > 500000:
                raise LoiMoPhong('Vòng lặp không thoát (FOR/CJ/CALL?) quanh dòng %d' % ds[p].dong)
            l = ds[p]
            s = pc.sim_cua(l)
            if bo_qua and s not in ('stl', 'stle'):
                p += 1
                continue
            if s is None:
                self.cb('Lệnh %s (dòng %d) không có trong hồ sơ: bỏ qua khi mô phỏng' % (l.ma, l.dong))
                p += 1
                continue
            th = l.th
            sp = l.sp or {}
            if s == 'nhan':
                acc, sau_ra = None, True
                p += 1
                continue
            # ---------------- tiếp điểm
            if s in pc.LOAD:
                v = self._tiep_diem(s, l, p)
                if sau_ra:
                    khoi, mps = [], []
                    sau_ra = False
                elif acc is not None:
                    khoi.append(acc)
                acc = v
                p += 1
                continue
            if s in pc.TIEP_DIEM:
                if acc is None:
                    acc = False
                if s in ('and', 'ani', 'andp', 'andf', 'cmp_and'):
                    acc = acc and self._tiep_diem(s, l, p)
                elif s in ('or', 'ori', 'orp', 'orf', 'cmp_or'):
                    acc = acc or self._tiep_diem(s, l, p)
                elif s == 'anb':
                    acc = (khoi.pop() if khoi else True) and acc
                elif s == 'orb':
                    acc = (khoi.pop() if khoi else False) or acc
                elif s == 'inv':
                    acc = not acc
                elif s == 'mep':
                    v = acc and not self.nho.get(p, False)
                    self.nho[p] = acc
                    acc = v
                elif s == 'mef':
                    v = (not acc) and self.nho.get(p, False)
                    self.nho[p] = acc
                    acc = v
                elif s == 'mps':
                    mps.append(acc)
                elif s == 'mrd':
                    acc = mps[-1] if mps else acc
                elif s == 'mpp':
                    acc = mps.pop() if mps else acc
                sau_ra = False
                p += 1
                continue
            # ---------------- cấu trúc
            if s == 'stl':
                key = th[0].key()
                truoc = key in self.stl_prev
                nay = bool(self.b.get(key))
                stl = key
                if nay:
                    stl_nay.add(key)
                    stl_dk, bo_qua = True, False
                elif truoc:
                    stl_dk, bo_qua = False, False
                else:
                    bo_qua = True
                acc, sau_ra = True, False
                p += 1
                continue
            if s == 'stle':
                stl, stl_dk, bo_qua = None, True, False
                acc, sau_ra = None, True
                p += 1
                continue
            if s == 'end':
                if p < self.end_cuoi:      # ranh giới giữa các program file
                    acc, sau_ra, khoi, mps = None, True, [], []
                    p += 1
                    continue
                break
            if s == 'fend':
                break
            if s == 'sret':
                if goi:
                    p = goi.pop()
                    acc, sau_ra = None, True
                    continue
                break
            if s == 'next':
                if lap and lap[-1][1] > 1:
                    lap[-1][1] -= 1
                    p = lap[-1][0]
                else:
                    if lap:
                        lap.pop()
                    p += 1
                acc, sau_ra = None, True
                continue
            if s == 'for':
                lap.append([p + 1, max(1, int(self.doc_so(th[0])))])
                acc, sau_ra = None, True
                p += 1
                continue
            if s == 'mcr':
                if mc:
                    mc.pop()
                acc, sau_ra = None, True
                p += 1
                continue
            if l.ma in pc.MA_KHONG_DK:
                acc, sau_ra = None, True
                p += 1
                continue
            # ---------------- lệnh có điều kiện
            dk = bool(acc) and stl_dk and all(mc)
            sau_ra = True
            if s == 'mcs':
                mc.append(bool(acc) and stl_dk and all(mc))
                if len(th) == 2:
                    self.ghi_bit(th[1], mc[-1])
                p += 1
                continue
            if s == 'cj':
                if dk:
                    p = self.nhan[th[0].raw] + 1
                    acc, sau_ra = None, True
                    continue
                p += 1
                continue
            if s == 'call':
                if dk:
                    goi.append(p + 1)
                    p = self.nhan[th[0].raw] + 1
                    acc, sau_ra = None, True
                    continue
                p += 1
                continue
            self._lenh(s, l, p, dk, stl)
            p += 1
        self.stl_prev = stl_nay

    def _so_sanh(self, l):
        sp = l.sp
        w, f = sp.get('w', 16), sp.get('f', False)
        a = self.doc_so(l.th[0], w, f)
        b = self.doc_so(l.th[1], w, f)
        op = sp['op']
        return {'=': a == b, '<>': a != b, '>': a > b, '<': a < b, '>=': a >= b, '<=': a <= b}[op]

    def _tiep_diem(self, s, l, p):
        if s.startswith('cmp'):
            return self._so_sanh(l)
        v = self.doc_bit(l.th[0])
        if s in ('ldi', 'ani', 'ori'):
            return not v
        if s in ('ldp', 'andp', 'orp'):
            r = v and not self.nho.get(p, False)
            self.nho[p] = v
            return r
        if s in ('ldf', 'andf', 'orf'):
            r = (not v) and self.nho.get(p, False)
            self.nho[p] = v
            return r
        return v

    # ------------------------------------------------------------ lệnh
    def _lenh(self, s, l, p, dk, stl):
        hs = self.hs
        th = l.th
        sp = l.sp
        w, f = sp.get('w', 16), sp.get('f', False)
        if s == 'out':
            t = th[0]
            kieu = self._kieu(t.pre) if t.pre else None
            if kieu == 'timer':
                self._timer_fx(t, th[1], dk)
            elif kieu == 'counter':
                self._counter(t, th[1], dk, xuong=False)
            else:
                self.ghi_bit(t, dk)
            return
        if s in ('tmr', 'tmr_a'):
            self._timer_xj(th[0], th[1], th[2], dk, giu=(s == 'tmr_a'))
            return
        if s in ('cnt', 'cnt_d'):
            if th[0].pre in ('HSC',):
                return
            self._counter(th[0], th[1], dk, xuong=(s == 'cnt_d'), w=w)
            return
        if s == 'pls':
            v = dk and not self.nho.get(p, False)
            self.nho[p] = dk
            self.ghi_bit(th[0], v)
            return
        if s == 'plf':
            v = (not dk) and self.nho.get(p, False)
            self.nho[p] = dk
            self.ghi_bit(th[0], v)
            return
        # chạy theo sườn (hậu tố P, lệnh Xinje kích bằng sườn)
        if sp.get('chay_suon') or sp.get('suon_tu_dong'):
            chay = dk and not self.nho.get(p, False)
            self.nho[p] = dk
        else:
            chay = dk
        if s in ('drva', 'drvi', 'plsv', 'zrn', 'stop'):
            self._xung(s, l, p, dk, chay)
            return
        if not chay:
            return
        if s == 'set':
            t = th[0]
            self.ghi_bit(t, True)
            if stl is not None and t.loai == 'tb' and self._kieu(t.pre) == 'bit' and t.pre in ('S', 'HS') \
                    and l.ma == 'SET' and t.key() != stl:
                self.b[stl] = False          # chuyển bước: tắt bước hiện tại
        elif s == 'rst':
            self._rst(th[0])
        elif s == 'alt':
            self.ghi_bit(th[0], not self.doc_bit(th[0]))
        elif s == 'mov':
            self.ghi_so(th[1], self.doc_so(th[0], w, f), w, f)
        elif s in ('add', 'sub', 'mul', 'div', 'wand', 'wor', 'wxor'):
            a, b = self.doc_so(th[0], w, f), self.doc_so(th[1], w, f)
            d = th[2]
            if s == 'add':
                self.ghi_so(d, a + b, w, f)
            elif s == 'sub':
                self.ghi_so(d, a - b, w, f)
            elif s == 'wand':
                self.ghi_so(d, int(a) & int(b), w)
            elif s == 'wor':
                self.ghi_so(d, int(a) | int(b), w)
            elif s == 'wxor':
                self.ghi_so(d, int(a) ^ int(b), w)
            elif s == 'mul':
                if f:
                    self.ghi_so(d, a * b, 32, True)
                elif w == 16:
                    self.ghi_so(d, a * b, 32)
                else:
                    r = a * b
                    pre, n = self._key(d)
                    self.ghi_so_key(pre, n, r & 0xFFFFFFFF, 32)
                    self.ghi_so_key(pre, n + 2, (r >> 32) & 0xFFFFFFFF, 32)
            elif s == 'div':
                if b == 0:
                    self.cb('Chia cho 0 ở dòng %d (PLC thật báo lỗi, kết quả không đổi)' % l.dong)
                    return
                if f:
                    self.ghi_so(d, a / b, 32, True)
                    return
                q = int(a / b)
                r = a - q * b
                pre, n = self._key(d)
                if w == 16:
                    self.ghi_so_key(pre, n, q, 16)
                    self.ghi_so_key(pre, n + 1, r, 16)
                else:
                    self.ghi_so_key(pre, n, q, 32)
                    self.ghi_so_key(pre, n + 2, r, 32)
        elif s in ('inc', 'dec', 'neg'):
            v = self.doc_so(th[0], w)
            v = v + 1 if s == 'inc' else (v - 1 if s == 'dec' else -v)
            self.ghi_so(th[0], v, w)
        elif s == 'cml':
            self.ghi_so(th[1], ~int(self.doc_so(th[0], w)), w)
        elif s == 'bmov':
            n = int(self.doc_so(th[2]))
            ps, ns = self._key(th[0])
            pd, nd = self._key(th[1])
            vals = [self.w16(ps, ns + k) for k in range(n)]
            for k, v in enumerate(vals):
                self.set16(pd, nd + k, v)
        elif s == 'fmov':
            n = int(self.doc_so(th[2]))
            v = self.doc_so(th[0], w)
            pd, nd = self._key(th[1])
            for k in range(n):
                self.ghi_so_key(pd, nd + k * (2 if w == 32 else 1), v, w)
        elif s in ('zrst', 'mset'):
            a, b = th
            if a.loai != 'tb' or b.loai != 'tb':
                return
            kieu = self._kieu(a.pre)
            for n in range(a.n, b.n + 1):
                if kieu == 'bit':
                    self.b[(a.pre, n)] = (s == 'mset')
                elif kieu in ('timer', 'counter'):
                    self._rst_key(a.pre, n)
                else:
                    self.set16(a.pre, n, 0)
        elif s == 'xch':
            a, b = self.doc_so(th[0], w), self.doc_so(th[1], w)
            self.ghi_so(th[0], b, w)
            self.ghi_so(th[1], a, w)
        elif s == 'cmp':
            a, b = self.doc_so(th[0], w, f), self.doc_so(th[1], w, f)
            pre, n = self._key(th[2])
            self.b[(pre, n)], self.b[(pre, n + 1)], self.b[(pre, n + 2)] = a > b, a == b, a < b
        elif s == 'zcp':
            lo, hi, v = (self.doc_so(t, w, f) for t in th[:3])
            pre, n = self._key(th[3])
            self.b[(pre, n)], self.b[(pre, n + 1)], self.b[(pre, n + 2)] = v < lo, lo <= v <= hi, v > hi
        elif s == 'mean':
            n = max(1, int(self.doc_so(th[2])))
            ps, ns = self._key(th[0])
            st = 2 if w == 32 else 1
            tong = sum(self.doc_so_key(ps, ns + k * st, w) for k in range(n))
            self.ghi_so(th[1], int(tong / n), w)
        elif s == 'flt':
            self.ghi_so(th[1], float(self.doc_so(th[0], w)), 32, True)
        elif s == 'int':
            self.ghi_so(th[1], int(self.doc_so(th[0], 32, True)), w)
        elif s == 'wtd':
            self.ghi_so(th[1], self.doc_so(th[0], 16), 32)
        elif s in ('sftl', 'sftr'):
            n1, n2 = int(self.doc_so(th[2])), int(self.doc_so(th[3]))
            ps, ns = self._key(th[0])
            pd, nd = self._key(th[1])
            cu = [bool(self.b.get((pd, nd + k))) for k in range(n1)]
            vao = [bool(self.b.get((ps, ns + k))) for k in range(n2)]
            # SFTL: dịch về phía số lớn, bit nguồn vào ở đầu thấp; SFTR: ngược lại
            moi = (vao + cu)[:n1] if s == 'sftl' else (cu + vao)[n2:n2 + n1]
            for k, v in enumerate(moi[:n1]):
                self.b[(pd, nd + k)] = v
        elif s == 'modbus':
            self.cb('Lệnh Modbus %s (dòng %d): GIẢ LẬP luôn thành công, không có dữ liệu thật từ thiết bị' % (l.ma, l.dong))
            cong = None
            if th and th[-1].loai == 'hang':
                cong = 'K%d' % th[-1].val
            info = hs.d.get('co_modbus', {}).get(cong or '', {})
            if info.get('ket_qua'):
                r = pc.phan_tich_th(info['ket_qua'], hs)
                self.set16(r.pre, r.n, 0)
            if info.get('ban'):
                self.b[pc.phan_tich_th(info['ban'], hs).key()] = False
        elif s == 'noop':
            self.cb('Lệnh %s (dòng %d): mô phỏng KHÔNG hỗ trợ, bỏ qua — phải kiểm trên máy thật' % (l.ma, l.dong))

    def _rst_key(self, pre, n):
        kieu = self._kieu(pre)
        if kieu in ('timer', 'counter'):
            self.tms.pop((pre, n), None)
            self.cur[(pre, n)] = 0
            self.b[(pre, n)] = False
        elif kieu == 'bit':
            self.b[(pre, n)] = False
        elif kieu == 'hsc':
            self.w[('HSCD', n)] = 0
            self.w[('HSCD', n + 1)] = 0
        else:
            self.set16(pre, n, 0)

    def _rst(self, t):
        if t.loai == 'bitw':
            self.ghi_bit(t, False)
            return
        pre, n = self._key(t)
        self._rst_key(pre, n)

    def _timer_xj(self, t, dat, dv, dk, giu):
        key = self._key(t)
        u = int(self.doc_so(dv)) or 100
        self.tdv[key] = u
        if dk:
            self.tms[key] = min(self.tms.get(key, 0) + self.quet_ms, 32767 * u)
        elif not giu:
            self.tms[key] = 0
        self.b[key] = self.tms.get(key, 0) >= int(self.doc_so(dat)) * u

    def _timer_fx(self, t, dat, dk):
        key = self._key(t)
        u, giu = self.hs.don_vi_timer_fx(key[1])
        self.tdv[key] = u
        if dk:
            self.tms[key] = min(self.tms.get(key, 0) + self.quet_ms, 32767 * u)
        elif not giu:
            self.tms[key] = 0
        self.b[key] = self.tms.get(key, 0) >= int(self.doc_so(dat)) * u

    def _counter(self, t, dat, dk, xuong=False, w=16):
        key = self._key(t)
        truoc = self.cnt_prev.get(key, False)
        self.cnt_prev[key] = dk
        cur = self.cur.get(key, 0)
        tb = self.hs.thiet_bi.get(key[0], {})
        w32 = w == 32 or (tb.get('w32_tu') is not None and key[1] >= tb['w32_tu'])
        dat_v = self.doc_so(dat, 32 if w32 else 16)
        if dk and not truoc:
            if tb.get('w32_tu') is not None and key[1] >= tb['w32_tu']:
                xuong = bool(self.b.get(('M', 8200 + key[1] - 200)))
            if xuong:
                cur -= 1
            elif self.hs.d.get('counter_dung_khi_du') and not w32:
                if cur < dat_v:
                    cur += 1
            else:
                cur += 1
            self.cur[key] = _s32(cur) if w32 else max(-32768, min(32767, cur))
        if xuong and not (tb.get('w32_tu') is not None and key[1] >= tb['w32_tu']):
            self.cb('Counter đếm xuống (%s): mô phỏng gần đúng, kiểm lại trên máy' % t.ten())
            self.b[key] = self.cur.get(key, 0) <= dat_v
        else:
            self.b[key] = self.cur.get(key, 0) >= dat_v

    # ------------------------------------------------------------ xung
    def _xung(self, s, l, p, dk, chay):
        hs = self.hs
        th = l.th
        ys = [t for t in th if t.loai == 'tb' and t.pre == 'Y']
        if not ys:
            return
        y = ys[0].ten()
        a = self.truc.get(y)
        if a is None:
            self.cb('%s (dòng %d): %s không có trong bảng trục xung của hồ sơ' % (l.ma, l.dong, y))
            return
        xinje = hs.d.get('so_sanh') == 'xinje'
        w = 32 if (xinje or l.ma.startswith('D')) else 16
        if s == 'stop':
            if dk and a['ban']:
                a['ban'] = False
                self.su_kien.append((self.t, '%s dừng bởi lệnh STOP (dòng %d)' % (y, l.dong)))
            return
        if s == 'plsv':
            if dk:
                f = self.doc_so(th[0], w)
                if not a['ban'] or a['chu'] == p:
                    if not a['ban']:
                        self.su_kien.append((self.t, '%s chạy tốc độ %d Hz (dòng %d)' % (y, f, l.dong)))
                    a.update(ban=f != 0, mode='vel', f=f, chu=p)
            elif a['chu'] == p and a['ban']:
                a['ban'] = False
                self.su_kien.append((self.t, '%s dừng (tắt điều kiện dòng %d)' % (y, l.dong)))
            return
        if s == 'zrn':
            if xinje:
                if chay and not a['ban']:
                    a.update(ban=True, mode='zrn_xj', het=self.t + 500, chu=p)
                    self.cb('ZRN (dòng %d): mô phỏng gần đúng, coi như về gốc sau 0,5 s' % l.dong)
            else:
                if dk and not a['ban'] and not self.fx_xong.get(p):
                    a.update(ban=True, mode='zrn_fx', f=self.doc_so(th[0], w), goc=th[2], chu=p)
                if not dk and a['chu'] == p and a['ban']:
                    a['ban'] = False
                if a['chu'] == p and not a['ban'] and dk:
                    self.fx_xong[p] = True
                if not dk:
                    self.fx_xong[p] = False
            return
        # drva / drvi
        dich = self.doc_so(th[0], w)
        f = self.doc_so(th[1], w)
        if xinje:
            if chay:
                if a['ban']:
                    self.su_kien.append((self.t, 'BỎ QUA %s dòng %d: %s đang chạy lệnh khác' % (l.ma, l.dong, y)))
                    return
                if f == 0:
                    self.cb('%s dòng %d: tần số = 0' % (l.ma, l.dong))
                    return
                d = dich if s == 'drva' else a['pos'] + dich
                a.update(ban=True, mode='pos', dich=d, f=f, chu=p)
                self.su_kien.append((self.t, '%s chạy tới %d, %d Hz (dòng %d)' % (y, d, f, l.dong)))
            return
        # FX: phải giữ điều kiện
        co_xong = hs.d.get('co_xong_lenh')
        if dk:
            if not a['ban'] and not self.fx_xong.get(p) and a['chu'] != p:
                if f == 0:
                    self.cb('%s dòng %d: tần số = 0' % (l.ma, l.dong))
                else:
                    d = dich if s == 'drva' else a['pos'] + dich
                    a.update(ban=True, mode='pos', dich=d, f=f, chu=p)
                    self.su_kien.append((self.t, '%s chạy tới %d, %d Hz (dòng %d)' % (y, d, f, l.dong)))
            elif a['chu'] == p and not a['ban']:
                self.fx_xong[p] = True
            if co_xong:
                self.b[pc.phan_tich_th(co_xong, hs).key()] = bool(self.fx_xong.get(p))
        else:
            if a['chu'] == p and a['ban']:
                a['ban'] = False
                self.su_kien.append((self.t, '%s DỪNG giữa chừng: điều kiện %s (dòng %d) tắt trước khi tới nơi'
                                     % (y, l.ma, l.dong)))
            if a['chu'] == p:
                a['chu'] = None
            self.fx_xong[p] = False


# ======================================================================= kịch bản
_RE_TG = re.compile(r'^(\d+(?:[.,]\d+)?)(ms|s|phut|ph|m)?$', re.I)


def doc_tg(s):
    m = _RE_TG.match(s.strip())
    if not m:
        raise ValueError('Không hiểu thời gian "%s" (viết 500ms, 2s, 1phut)' % s)
    v = float(m.group(1).replace(',', '.'))
    u = (m.group(2) or 'ms').lower()
    return int(v * {'ms': 1, 's': 1000, 'phut': 60000, 'ph': 60000, 'm': 60000}[u])


_RE_DK = re.compile(r'^([A-Za-z]+\d+(?:\.[0-9A-Fa-f]+)?)(?::([dfvDFV]))?(<>|!=|>=|<=|=|>|<)(-?[\d.]+|ON|OFF|on|off)$')


class DieuKien:
    def __init__(self, s, hs):
        m = _RE_DK.match(s.strip())
        if not m:
            raise ValueError('Không hiểu điều kiện "%s" (ví dụ Y0=1, D100>=5, HSD0:d=400)' % s)
        self.raw = s
        self.th = pc.phan_tich_th(m.group(1), hs)
        if self.th.loai not in ('tb', 'bitw'):
            raise ValueError('Không hiểu địa chỉ "%s"' % m.group(1))
        k = (m.group(2) or '').lower()
        self.w = 32 if k in ('d', 'f') else 16
        self.f = k == 'f'
        self.v_gt = k == 'v'          # giá trị đang đếm của timer/counter (FX: C100:v)
        self.op = '<>' if m.group(3) == '!=' else m.group(3)
        v = m.group(4).upper()
        self.v = 1 if v == 'ON' else 0 if v == 'OFF' else float(v) if '.' in v else int(v)

    def gia_tri(self, may):
        kieu = may._kieu(self.th.pre)
        if self.v_gt and kieu in ('timer', 'counter'):
            return may._gia_tri(*may._key(self.th))
        if self.th.loai == 'bitw' or kieu in ('bit', 'timer', 'counter') and self.w == 16 and not self.f:
            return int(may.doc_bit(self.th))
        return may.doc_so(self.th, self.w, self.f)

    def dung(self, may):
        a, b = self.gia_tri(may), self.v
        return {'=': a == b, '<>': a != b, '>': a > b, '<': a < b, '>=': a >= b, '<=': a <= b}[self.op]


class Gan:
    def __init__(self, s, hs):
        if '=' not in s:
            raise ValueError('Không hiểu phép gán "%s" (ví dụ X0=1, D100=50)' % s)
        a, v = s.split('=', 1)
        k = ''
        if ':' in a:
            a, k = a.split(':', 1)
        self.th = pc.phan_tich_th(a.strip(), hs)
        if self.th.loai not in ('tb', 'bitw'):
            raise ValueError('Không hiểu địa chỉ "%s"' % a)
        self.w = 32 if k.lower() in ('d', 'f') else 16
        self.f = k.lower() == 'f'
        v = v.strip().upper()
        self.v = 1 if v == 'ON' else 0 if v == 'OFF' else float(v) if '.' in v else int(v)

    def lam(self, may):
        kieu = may._kieu(self.th.pre)
        if self.th.loai == 'bitw' or kieu == 'bit':
            if self.th.pre == 'X':
                may.vao[self.th.key()] = bool(self.v)
            may.ghi_bit(self.th, bool(self.v))
        else:
            may.ghi_so(self.th, self.v, self.w, self.f)


class KichBan:
    def __init__(self, ten):
        self.ten = ten
        self.buoc = []    # (dong, lenh, tham_so)


def doc_kich_ban(text, hs):
    cai = {'quet': 10, 'nhan_ms': 200}
    chung = []
    mo_hinh = []
    kbs = []
    kb = None
    for i, line in enumerate(text.splitlines(), 1):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        tok = line.split()
        lenh = tok[0].upper().rstrip(':')
        ts = tok[1:]
        try:
            if lenh == 'KICH_BAN':
                kb = KichBan(' '.join(ts) or 'kịch bản %d' % (len(kbs) + 1))
                kbs.append(kb)
            elif lenh == 'QUET':
                cai['quet'] = doc_tg(ts[0])
            elif lenh == 'NHAN_MS':
                cai['nhan_ms'] = doc_tg(ts[0])
            elif lenh == 'MO_HINH':
                phan = [x.strip() for x in ' '.join(ts).split('->')]
                if len(phan) == 2:
                    phan = [phan[0], '0ms', phan[1]]
                dks = [DieuKien(x, hs) for x in phan[0].split()]
                gans = [Gan(x, hs) for x in phan[2].split()]
                mo_hinh.append({'dong': i, 'dk': dks, 'tre': doc_tg(phan[1]), 'gan': gans, 'tu': None, 'da': False})
            elif kb is None and lenh == 'DAT':
                chung.extend(Gan(x, hs) for x in ts)
            elif kb is None:
                raise ValueError('Lệnh %s phải nằm sau một dòng KICH_BAN' % lenh)
            elif lenh in ('DAT', 'GHI'):
                kb.buoc.append((i, 'DAT', [Gan(x, hs) for x in ts]))
            elif lenh == 'NHAN':
                tg = doc_tg(ts[1]) if len(ts) > 1 else None
                kb.buoc.append((i, 'NHAN', (Gan(ts[0] + '=1', hs), Gan(ts[0] + '=0', hs), tg)))
            elif lenh == 'CHO':
                kb.buoc.append((i, 'CHO', doc_tg(ts[0])))
            elif lenh == 'KIEM':
                kb.buoc.append((i, 'KIEM', [DieuKien(x, hs) for x in ts]))
            elif lenh == 'CHO_DEN':
                j = [k for k, x in enumerate(ts) if x.upper() == 'TOI_DA']
                if not j:
                    raise ValueError('CHO_DEN cần TOI_DA <thời gian>')
                kb.buoc.append((i, 'CHO_DEN', ([DieuKien(x, hs) for x in ts[:j[0]]], doc_tg(ts[j[0] + 1]))))
            elif lenh == 'KIEM_SUOT':
                kb.buoc.append((i, 'KIEM_SUOT', (doc_tg(ts[0]), [DieuKien(x, hs) for x in ts[1:]])))
            elif lenh == 'MAT_DIEN':
                kb.buoc.append((i, 'MAT_DIEN', doc_tg(ts[0]) if ts else 0))
            elif lenh in ('TAT_MO_HINH', 'BAT_MO_HINH'):
                kb.buoc.append((i, lenh, None))
            elif lenh == 'GHI_CHU':
                kb.buoc.append((i, 'GHI_CHU', ' '.join(ts)))
            else:
                raise ValueError('Không hiểu lệnh kịch bản "%s"' % lenh)
        except (ValueError, IndexError) as e:
            raise SystemExit('Lỗi file kịch bản, dòng %d: %s\n    %s' % (i, e, line))
    return cai, chung, mo_hinh, kbs


class ChayKichBan:
    def __init__(self, hs, ds, cai, chung, mo_hinh, vet=None):
        self.hs, self.ds = hs, ds
        self.cai, self.chung, self.mo_hinh = cai, chung, mo_hinh
        self.vet = vet or []
        self.bang_vet = []
        self.nghe = None      # hàm gọi sau mỗi vòng quét: nghe(may) (dùng cho báo cáo trực quan)
        self.moc = None       # danh sách (t, dòng kịch bản, lệnh) khi bắt đầu mỗi bước kịch bản

    def _quet(self, may):
        if self.mh_bat:
            for r in self.mo_hinh:
                if all(d.dung(may) for d in r['dk']):
                    if r['tu'] is None:
                        r['tu'] = may.t
                    if not r['da'] and may.t - r['tu'] >= r['tre']:
                        for g in r['gan']:
                            g.lam(may)
                        r['da'] = True
                else:
                    r['tu'], r['da'] = None, False
        may.quet()
        if self.nghe:
            self.nghe(may)
        if self.vet:
            dong = tuple(self._gt(may, v) for v in self.vet)
            if not self.bang_vet or self.bang_vet[-1][1] != dong:
                self.bang_vet.append((may.t, dong))

    @staticmethod
    def _gt(may, ten):
        try:
            return DieuKien(ten + '=0', may.hs).gia_tri(may)
        except ValueError:
            return '?'

    def chay(self, kb):
        may = MayAo(self.hs, self.ds, self.cai['quet'])
        self.mh_bat = True
        self.bang_vet = []
        for r in self.mo_hinh:
            r['tu'], r['da'] = None, False
        for g in self.chung:
            g.lam(may)
        loi = None
        if self.nghe:
            self.nghe(may)
        for dong, lenh, ts in kb.buoc:
            if self.moc is not None:
                self.moc.append((may.t, dong, lenh))
            if lenh == 'DAT':
                for g in ts:
                    g.lam(may)
                self._quet(may)
            elif lenh == 'NHAN':
                bat, tat, tg = ts
                bat.lam(may)
                het = may.t + (tg or self.cai['nhan_ms'])
                while may.t < het:
                    self._quet(may)
                tat.lam(may)
                self._quet(may)
            elif lenh == 'CHO':
                het = may.t + ts
                while may.t < het:
                    self._quet(may)
            elif lenh == 'KIEM':
                sai = [d for d in ts if not d.dung(may)]
                if sai:
                    loi = (dong, 'KIEM', sai)
                    break
            elif lenh == 'CHO_DEN':
                dks, toi_da = ts
                het = may.t + toi_da
                while not all(d.dung(may) for d in dks):
                    if may.t >= het:
                        loi = (dong, 'CHO_DEN', [d for d in dks if not d.dung(may)])
                        break
                    self._quet(may)
                if loi:
                    break
            elif lenh == 'KIEM_SUOT':
                tg, dks = ts
                het = may.t + tg
                while may.t < het:
                    self._quet(may)
                    sai = [d for d in dks if not d.dung(may)]
                    if sai:
                        loi = (dong, 'KIEM_SUOT', sai)
                        break
                if loi:
                    break
            elif lenh == 'MAT_DIEN':
                may.bat_nguon()
                may.t += ts
                for g in self.chung:
                    if g.th.pre == 'X':
                        g.lam(may)
                for k in list(may.vao):
                    may.b[k] = may.vao[k]
                self._quet(may)
            elif lenh == 'TAT_MO_HINH':
                self.mh_bat = False
            elif lenh == 'BAT_MO_HINH':
                self.mh_bat = True
        return may, loi


def _fmt_tg(ms):
    return '%.2fs' % (ms / 1000.0)


def bao_cao(kb, may, loi, cr, vet):
    trang = 'KHÔNG ĐẠT' if loi else 'ĐẠT'
    print('\n### KỊCH BẢN: %s  →  %s  (thời gian mô phỏng %s)' % (kb.ten, trang, _fmt_tg(may.t)))
    if loi:
        dong, lenh, sai = loi
        print('  Sai ở dòng %d của file kịch bản (%s), lúc t = %s:' % (dong, lenh, _fmt_tg(may.t)))
        for d in sai:
            print('    - mong đợi %s, thực tế %s = %s' % (d.raw, d.th.ten(), d.gia_tri(may)))
    if may.su_kien:
        print('  Sự việc trục xung:')
        for t, s in may.su_kien[-12:]:
            print('    %s  %s' % (_fmt_tg(t), s))
    if may.canh_bao:
        print('  Lưu ý mô phỏng:')
        for m in may.canh_bao:
            print('    - ' + m)
    if vet and cr.bang_vet:
        print('  Diễn biến (%s):' % ' '.join(vet))
        print('    %-9s %s' % ('t', ' '.join('%8s' % v for v in vet)))
        rows = cr.bang_vet
        if len(rows) > 60:
            print('    (… bỏ %d dòng đầu)' % (len(rows) - 60))
            rows = rows[-60:]
        for t, row in rows:
            print('    %-9s %s' % (_fmt_tg(t), ' '.join('%8s' % (('%.3g' % x) if isinstance(x, float) else x) for x in row)))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Mô phỏng chương trình PLC và chạy kịch bản thử.')
    ap.add_argument('file')
    ap.add_argument('--plc', required=True)
    ap.add_argument('--kb', help='file kịch bản .kb')
    ap.add_argument('--vet', help='các địa chỉ cần theo dõi, ví dụ "Y0 Y1 M0 D2000"')
    ap.add_argument('--chay', help='không có kịch bản: chạy trong thời gian này, ví dụ 3s')
    ap.add_argument('--dat', help='không có kịch bản: đặt sẵn, ví dụ "X2=1 HD0=5"')
    a = ap.parse_args()
    hs = pc.doc_ho_so(a.plc)
    ds = pc.doc_chuong_trinh(pc.doc_file(a.file), hs)
    vet = a.vet.split() if a.vet else []
    if a.kb:
        cai, chung, mo_hinh, kbs = doc_kich_ban(pc.doc_file(a.kb), hs)
    else:
        if not a.chay:
            raise SystemExit('Cần --kb <file kịch bản> hoặc --chay <thời gian>.')
        hs_ = hs
        cai, chung, mo_hinh = {'quet': 10, 'nhan_ms': 200}, [Gan(x, hs_) for x in (a.dat or '').split()], []
        kb = KichBan('chạy tự do %s' % a.chay)
        kb.buoc.append((0, 'CHO', doc_tg(a.chay)))
        kbs = [kb]
        if not vet:
            vet = sorted({t.ten() for l in ds for t in l.th if t.loai == 'tb' and t.pre == 'Y'})
    print('=== MÔ PHỎNG: %s | hồ sơ %s | vòng quét %d ms ===' % (a.file, hs.id, cai['quet']))
    if hs.d.get('muc_tin_cay') != 'A':
        print('!! Hồ sơ mức %s: mô phỏng theo hành vi FX3U chuẩn, máy thật có thể khác.' % hs.d.get('muc_tin_cay'))
    cr = ChayKichBan(hs, ds, cai, chung, mo_hinh, vet)
    dat = 0
    for kb in kbs:
        try:
            may, loi = cr.chay(kb)
        except LoiMoPhong as e:
            print('\n### KỊCH BẢN: %s  →  LỖI MÔ PHỎNG: %s' % (kb.ten, e))
            continue
        bao_cao(kb, may, loi, cr, vet)
        dat += 0 if loi else 1
    print('\n--- Kết quả: %d/%d kịch bản ĐẠT' % (dat, len(kbs)))
    return 0 if dat == len(kbs) else 1


if __name__ == '__main__':
    sys.exit(main())
