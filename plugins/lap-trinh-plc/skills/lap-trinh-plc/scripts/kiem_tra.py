# -*- coding: utf-8 -*-
"""SOÁT LỖI chương trình PLC dạng danh sách lệnh (Instruction List).

Cách dùng:
    python kiem_tra.py <chuong-trinh.txt> --plc xinje-xd --model XD3-16T-E [--io io.csv]
    python kiem_tra.py <chuong-trinh.txt> --plc mitsubishi-fx3u --model FX3U-32MT/ES --io io.csv
    python kiem_tra.py <chuong-trinh.txt> --plc fx3u-trung-quoc-kw3u --vao 24 --ra 16
    python kiem_tra.py --ds                      # liệt kê hồ sơ PLC có sẵn

Mức báo:
    LOI       sai chắc chắn (cú pháp, địa chỉ, cấu trúc, cuộn dây kép…) → phải sửa
    CANH_BAO  nhiều khả năng sai hoặc nguy hiểm → phải xem lại, sửa hoặc ghi lý do
    GOI_Y     nên xem

Tắt một cảnh báo đã cân nhắc kỹ: thêm vào cuối dòng lệnh  ; @bo-qua:MA_LOI  (ghi lý do bên cạnh).
Mã thoát: 0 = không có LOI, 1 = có LOI, 2 = lỗi khi chạy công cụ.
"""
import argparse
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plc_core as pc  # noqa: E402

MUC = {'LOI': 0, 'CANH_BAO': 1, 'GOI_Y': 2}


class KiemTra:
    def __init__(self, hs, ds, io=None):
        self.hs = hs
        self.ds = ds
        self.io = io or []
        self.kq = []
        self.ghi = defaultdict(list)      # (pre,n) -> [(dong, ma, kieu_ghi)]
        self.doc = defaultdict(list)      # (pre,n) -> [(dong, ma)]
        self.ghi_kxd = set()              # tiền tố có ghi khối không xác định được độ dài
        self.w32 = defaultdict(list)      # (pre,n) -> dòng, dùng như số 32 bit (chiếm n, n+1)
        self.w16 = defaultdict(list)      # (pre,n) -> dòng, dùng như số 16 bit
        self.w16_hang = defaultdict(list) # (pre,n) -> dòng, chỉ được MOV hằng 16 bit (ghép 16→32 bit)
        self.ghi32 = defaultdict(list)    # ô được ghi một số 32 bit (MUL 16 bit cũng ra 32 bit)
        self.ghi16 = defaultdict(list)
        self.doc32 = defaultdict(list)
        self.doc16 = defaultdict(list)
        self.du_div = {}                  # ô chứa SỐ DƯ của DIV 16 bit -> lệnh DIV
        self.phu_thuoc = defaultdict(set) # thiết bị được ghi -> các thiết bị đọc trong dòng mạch
        self.stl_cua = {}                 # chỉ số lệnh -> bước STL đang mở
        self.y_xung = defaultdict(list)   # 'Y0' -> dòng lệnh xung
        self.bit_suon = set()             # bit tạo bởi PLS/PLF

    # ------------------------------------------------------------ báo
    def bao(self, muc, ma, l, tb):
        if l is not None and (('*' in l.bo_qua) or (ma in l.bo_qua)):
            return
        self.kq.append({'muc': muc, 'ma': ma, 'dong': l.dong if l else 0,
                        'lenh': l.goc.strip() if l else '', 'thong_bao': tb})

    # ------------------------------------------------------------ chạy
    def chay(self):
        self.kiem_bay_va_cu_phap()
        self.kiem_cau_truc()
        self.thu_thap()
        self.kiem_cuon_kep()
        self.kiem_32bit()
        self.kiem_suon()
        self.kiem_doc_ghi()
        self.kiem_xung()
        self.kiem_io()
        self.kiem_an_toan()
        self.kq.sort(key=lambda r: (MUC[r['muc']], r['dong']))
        return self.kq

    # ------------------------------------------------------------ 1. bẫy + cú pháp + địa chỉ
    def kiem_bay_va_cu_phap(self):
        hs = self.hs
        for l in self.ds:
            dong = ' '.join([l.ma] + l.ops).upper().translate(pc.FULLWIDTH)
            co_bay = False
            for rx, muc, tb in hs.bay:
                if rx.search(dong):
                    self.bao(muc, 'BAY', l, tb)
                    co_bay = co_bay or muc == 'LOI'
            if l.ma == 'NHAN':
                continue
            if not l.sp:
                if not co_bay:
                    self.bao('CANH_BAO', 'LENH_LA', l,
                             'Lệnh "%s" không có trong hồ sơ %s. Có thể gõ sai, hoặc là lệnh hiếm: '
                             'tra manual (tra.py) trước khi dùng, rồi bổ sung vào hồ sơ.' % (l.ma, hs.id))
                continue
            tts = l.sp['tt'] if isinstance(l.sp['tt'], list) else [l.sp['tt']]
            mau = [t.split() for t in tts]
            hop = [m for m in mau if len(m) == len(l.ops)]
            if not hop:
                self.bao('LOI', 'SO_TOAN_HANG', l, '%s cần %s toán hạng, đang có %d.'
                         % (l.ma, ' hoặc '.join(str(len(m)) for m in mau), len(l.ops)))
                continue
            loi_tot = None
            for m in hop:
                loi = [self._kiem_loai(k, t, l) for k, t in zip(m, l.th)]
                loi = [x for x in loi if x]
                if not loi:
                    loi_tot = []
                    break
                if loi_tot is None or len(loi) < len(loi_tot):
                    loi_tot = loi
            for x in loi_tot or []:
                self.bao('LOI', 'LOAI_TOAN_HANG', l, x)
            for t in l.th:
                self._kiem_dia_chi(t, l)
            # timer Xinje: đơn vị
            if l.sp['sim'] in ('tmr', 'tmr_a') and len(l.th) == 3:
                u = l.th[2]
                dvh = hs.timer.get('don_vi_hop_le', [])
                if u.loai == 'hang' and dvh and u.val not in dvh:
                    self.bao('LOI', 'DON_VI_TIMER', l, 'Đơn vị timer chỉ được K1 (1 ms), K10 (10 ms) hoặc K100 (100 ms).')
            if l.sp['sim'] in ('tmr', 'tmr_a', 'out') and len(l.th) == 2 and l.th[1].loai == 'hang':
                if isinstance(l.th[1].val, int) and not (0 <= l.th[1].val <= 32767):
                    self.bao('LOI', 'GIA_TRI_DAT', l, 'Giá trị đặt timer/counter 16 bit phải trong 0–32767.')
            if l.sp['sim'] in ('tmr', 'tmr_a') and len(l.th) >= 2 and l.th[1].loai == 'hang' and l.th[1].val == 0:
                self.bao('CANH_BAO', 'GIA_TRI_DAT', l, 'Timer đặt 0: xong ngay lập tức.')

    def _kiem_loai(self, k, t, l):
        hs = self.hs
        if t.loai == 'la':
            return 'Không hiểu toán hạng "%s".' % t.raw
        tb = hs.thiet_bi.get(t.pre, {}) if t.pre else {}
        kieu = tb.get('kieu')
        if k == 'x':
            return None
        if k == 'b':
            if t.loai == 'bitw' or (t.loai == 'tb' and kieu in ('bit', 'timer', 'counter')):
                return None
            return '"%s" không phải bit (cần X, Y, M, S, T, C… hoặc D0.5).' % t.raw
        if k == 'o':
            if t.loai == 'bitw' or (t.loai == 'tb' and kieu == 'bit'):
                if tb.get('chi_doc'):
                    return 'Không được ghi vào ngõ vào %s.' % t.raw
                return None
            return '"%s" không ghi được như một bit/cuộn dây.' % t.raw
        if k == 'r':
            if t.loai in ('tb', 'bitw') and not tb.get('chi_doc'):
                return None
            return 'RST không dùng được với "%s".' % t.raw
        if k in ('s', 'n'):
            if t.loai in ('hang', 'kn'):
                return None
            if t.loai == 'tb' and kieu in ('word', 'timer', 'counter', 'hsc'):
                if kieu in ('timer', 'counter') and hs.d.get('so_sanh') == 'xinje':
                    return 'Xinje đọc giá trị timer/counter bằng TD/CD (ví dụ TD5), không dùng %s.' % t.raw
                return None
            return '"%s" không dùng làm số được.' % t.raw
        if k == 'd':
            if t.loai == 'hang':
                return 'Đích ghi không được là hằng số (%s).' % t.raw
            if t.loai == 'kn' and t.pre != 'X':
                return None
            if t.loai == 'tb' and kieu in ('word', 'timer', 'counter', 'hsc') and not tb.get('chi_doc'):
                return None
            return 'Không ghi số vào "%s" được.' % t.raw
        if k == 'k':
            return None if t.loai == 'hang' else 'Chỗ này cần hằng số K…'
        if k == 't':
            return None if (t.loai == 'tb' and kieu == 'timer') else 'Cần một timer (T…), đang là %s.' % t.raw
        if k == 'c':
            return None if (t.loai == 'tb' and kieu == 'counter') else 'Cần một counter (C…), đang là %s.' % t.raw
        if k == 'u':
            return None if t.loai == 'hang' else 'Đơn vị timer phải là hằng K1 / K10 / K100.'
        if k == 'p':
            return None if (t.loai == 'nhan' and t.pre == 'P') else 'Cần nhãn P…, đang là %s.' % t.raw
        if k == 'y':
            return None if (t.loai == 'tb' and t.pre == 'Y') else 'Cần chân ngõ ra Y…, đang là %s.' % t.raw
        return None

    def _kiem_dia_chi(self, t, l):
        hs = self.hs
        if t.loai not in ('tb', 'bitw', 'kn', 'nhan'):
            if t.idx is not None:
                self._kiem_dia_chi(t.idx, l)
            return
        tb = hs.thiet_bi[t.pre]
        if t.n == -1:
            self.bao('LOI', 'BAT_PHAN', l, '%s%s sai: X/Y đánh số bát phân (X0–X7 rồi X10), không có chữ số 8, 9.'
                     % (t.pre, t.so))
            return
        if t.pre in hs.bat_phan and t.so and len(t.so) >= 5 and hs.d.get('so_sanh') == 'xinje':
            return   # module mở rộng Xinje X10000…
        dau = t.n
        cuoi = t.n + (t.kn * 4 - 1 if t.loai == 'kn' else 0)
        khoang = tb.get('khoang') or [[0, tb.get('max', 10 ** 9) if t.pre not in hs.bat_phan
                                       else int(str(tb.get('max', 0)), 8)]]
        if not any(a <= dau and cuoi <= b for a, b in khoang):
            self.bao('LOI', 'NGOAI_VUNG', l, '%s nằm ngoài vùng nhớ của %s (%s).'
                     % (t.ten(), hs.id, ', '.join('%s–%s' % (pc.ten_tb(t.pre, a), pc.ten_tb(t.pre, b))
                                                   for a, b in khoang)))
            return
        if t.pre == 'X' and hs.so_vao and cuoi >= hs.so_vao:
            self.bao('LOI', 'NGOAI_MODEL', l, '%s không có trên %s (chỉ X0–%s).'
                     % (t.ten(), hs.model or 'model này', pc.ten_tb('X', hs.so_vao - 1)))
        if t.pre == 'Y' and hs.so_ra and cuoi >= hs.so_ra:
            self.bao('LOI', 'NGOAI_MODEL', l, '%s không có trên %s (chỉ Y0–%s).'
                     % (t.ten(), hs.model or 'model này', pc.ten_tb('Y', hs.so_ra - 1)))
        if t.idx is not None:
            self._kiem_dia_chi(t.idx, l)

    # ------------------------------------------------------------ 2. cấu trúc
    def kiem_cau_truc(self):
        hs = self.hs
        acc = False            # đang có kết quả logic
        sau_ra = True          # vừa qua lệnh ngõ ra
        khoi = 0               # số khối LD chờ ANB/ORB
        mps = 0
        group = []
        stl = None
        stl_mo = None
        mc = []
        for_ = []
        nhan = {}
        goi = []
        fend = None
        co_end = False
        xinje = hs.d.get('so_sanh') == 'xinje'
        for i, l in enumerate(self.ds):
            s = pc.sim_cua(l)
            if s is None:
                # lệnh lạ (đã báo ở bước 1): đoán loại theo tên để không báo lỗi dây chuyền
                if l.ma.startswith(('AND', 'ANI', 'OR')):
                    acc, sau_ra = True, False
                elif l.ma.startswith('LD'):
                    if sau_ra:
                        khoi, mps = 0, 0
                    acc, sau_ra = True, False
                else:
                    sau_ra = True
                continue
            self.stl_cua[i] = stl
            if l.ma == 'NHAN':
                p = l.ops[0]
                if p in nhan:
                    self.bao('LOI', 'CAU_TRUC', l, 'Nhãn %s bị đặt hai lần (dòng %d).' % (p, nhan[p].dong))
                nhan[p] = l
                acc, sau_ra, khoi = False, True, 0
                continue
            if s in pc.LOAD:
                if sau_ra:
                    if khoi:
                        self.bao('LOI', 'CAU_TRUC', l, 'Dòng mạch trước còn %d khối LD chưa nối bằng ANB/ORB.' % khoi)
                    if mps:
                        self.bao('LOI', 'CAU_TRUC', l, 'Dòng mạch trước có MPS chưa đóng bằng MPP.')
                    khoi, mps = 0, 0
                    sau_ra = False
                elif acc:
                    khoi += 1
                acc = True
                continue
            if s in pc.TIEP_DIEM:
                if not acc and not (stl is not None and sau_ra is False):
                    self.bao('LOI', 'CAU_TRUC', l, '%s đứng đầu dòng mạch: thiếu LD/LDI phía trước.' % l.ma)
                if s in ('anb', 'orb'):
                    if khoi < 1:
                        self.bao('LOI', 'CAU_TRUC', l, '%s không có khối LD nào để nối.' % l.ma)
                    else:
                        khoi -= 1
                elif s == 'mps':
                    mps += 1
                    if mps > 11:
                        self.bao('LOI', 'CAU_TRUC', l, 'MPS lồng quá 11 tầng.')
                elif s == 'mpp':
                    if mps < 1:
                        self.bao('LOI', 'CAU_TRUC', l, 'MPP không có MPS tương ứng.')
                    mps = max(0, mps - 1)
                elif s == 'mrd' and mps < 1:
                    self.bao('LOI', 'CAU_TRUC', l, 'MRD không có MPS tương ứng.')
                acc = True
                sau_ra = False
                continue
            # các lệnh còn lại
            if l.ma in ('GROUP',):
                group.append(l)
            elif l.ma == 'GROUPE':
                if not group:
                    self.bao('LOI', 'CAU_TRUC', l, 'GROUPE không có GROUP mở trước.')
                else:
                    group.pop()
            elif s == 'stl':
                if xinje and stl is not None:
                    self.bao('LOI', 'CAU_TRUC', l, 'STL mới mở khi STL %s (dòng %d) chưa đóng bằng STLE.'
                             % (stl, stl_mo.dong))
                stl, stl_mo = l.ops[0].upper() if l.ops else '?', l
                acc, sau_ra, khoi = True, False, 0
                self.stl_cua[i] = stl
                continue
            elif s == 'stle':
                if stl is None:
                    self.bao('LOI', 'CAU_TRUC', l, '%s không có STL mở trước.' % l.ma)
                stl = None
            elif s == 'mcs':
                mc.append(l)
            elif s == 'mcr':
                if not mc:
                    self.bao('LOI', 'CAU_TRUC', l, 'MCR không có MCS/MC mở trước.')
                else:
                    mc.pop()
            elif s == 'for':
                for_.append(l)
            elif s == 'next':
                if not for_:
                    self.bao('LOI', 'CAU_TRUC', l, 'NEXT không có FOR.')
                else:
                    for_.pop()
            elif s in ('call', 'cj'):
                goi.append(l)
            elif s == 'fend':
                if fend is None:
                    fend = l
            elif s == 'end':
                co_end = True
            if l.ma not in pc.MA_KHONG_DK and not acc and not (stl is not None):
                self.bao('LOI', 'CAU_TRUC', l, '%s không có điều kiện phía trước (thiếu LD…).' % l.ma)
            if l.ma not in pc.MA_KHONG_DK:
                sau_ra = True
            else:
                acc, sau_ra = False, True
                khoi = 0
        for g in group:
            self.bao('LOI', 'CAU_TRUC', g, 'GROUP chưa có GROUPE đóng lại.')
        if stl is not None and xinje:
            self.bao('LOI', 'CAU_TRUC', stl_mo, 'STL %s chưa đóng bằng STLE.' % stl)
        if stl is not None and not xinje:
            self.bao('LOI', 'CAU_TRUC', stl_mo, 'Khối STL chưa kết thúc bằng RET.')
        for m in mc:
            self.bao('LOI', 'CAU_TRUC', m, '%s chưa có MCR đóng lại.' % m.ma)
        for f in for_:
            self.bao('LOI', 'CAU_TRUC', f, 'FOR chưa có NEXT.')
        for g in goi:
            p = g.ops[0].upper() if g.ops else ''
            if p not in nhan:
                self.bao('LOI', 'CAU_TRUC', g, '%s tới nhãn %s nhưng không có nhãn này.' % (g.ma, p))
            elif g.ma.startswith('CALL'):
                if fend is None:
                    self.bao('LOI', 'CAU_TRUC', g, 'Có CALL nhưng không có FEND: chương trình con phải đặt sau FEND.')
                elif nhan[p].dong < fend.dong:
                    self.bao('LOI', 'CAU_TRUC', nhan[p], 'Chương trình con %s phải đặt SAU FEND.' % p)
        if fend is not None:
            # mỗi chương trình con phải có SRET
            sau = [l for l in self.ds if l.dong > fend.dong]
            dang = None
            for l in sau:
                if l.ma == 'NHAN' and l.ops[0].startswith('P'):
                    if dang is not None:
                        self.bao('LOI', 'CAU_TRUC', dang, 'Chương trình con %s thiếu SRET.' % dang.ops[0])
                    dang = l
                elif l.ma == 'SRET':
                    dang = None
            if dang is not None:
                self.bao('LOI', 'CAU_TRUC', dang, 'Chương trình con %s thiếu SRET.' % dang.ops[0])
        if not co_end:
            self.bao('GOI_Y', 'CAU_TRUC', None, 'Không có END ở cuối (phần mềm thường tự thêm, không sao).')

    # ------------------------------------------------------------ 3. thu thập đọc/ghi
    def _ghi(self, t, l, kieu, dem=1):
        if t is None or t.loai not in ('tb', 'bitw', 'kn'):
            return
        if t.loai == 'bitw':
            self.ghi[(t.pre, t.n)].append((l.dong, l.ma, 'bitw'))
            return
        if t.loai == 'kn':
            for k in range(t.kn * 4):
                self.ghi[(t.pre, t.n + k)].append((l.dong, l.ma, kieu))
            return
        if dem is None:
            self.ghi_kxd.add(t.pre)
            dem = 1
        for k in range(dem):
            self.ghi[(t.pre, t.n + k)].append((l.dong, l.ma, kieu))

    def _doc(self, t, l, dem=1):
        if t is None:
            return
        if t.idx is not None:
            self._doc(t.idx, l)
        if t.loai not in ('tb', 'bitw', 'kn'):
            return
        if t.loai == 'kn':
            for k in range(t.kn * 4):
                self.doc[(t.pre, t.n + k)].append((l.dong, l.ma))
            return
        for k in range(dem or 1):
            self.doc[(t.pre, t.n + k)].append((l.dong, l.ma))

    @staticmethod
    def _dem(t):
        return t.val if (t is not None and t.loai == 'hang' and isinstance(t.val, int)) else None

    def thu_thap(self):
        hs = self.hs
        doc_dong = []   # thiết bị đọc trong dòng mạch hiện tại
        sau_ra = True
        for i, l in enumerate(self.ds):
            s = pc.sim_cua(l)
            if not s or not l.sp and s != 'nhan':
                continue
            th = l.th
            if s in pc.LOAD and sau_ra:
                doc_dong = []
                sau_ra = False
            if s == 'stl':
                doc_dong = [th[0].key()] if th and th[0].loai == 'tb' else []
                if th:
                    self._doc(th[0], l)
                continue
            if s in pc.LOAD or s in pc.TIEP_DIEM:
                for t in th:
                    self._doc(t, l)
                    if t.loai in ('tb', 'bitw'):
                        doc_dong.append(t.key())
                    if s.startswith('cmp') and t.loai == 'tb':
                        (self.w32 if l.sp.get('w') == 32 else self.w16)[t.key()].append(l.dong)
                continue
            if l.ma in pc.MA_KHONG_DK:
                if s in ('end', 'fend', 'sret', 'stle', 'nhan'):
                    sau_ra = True
                    doc_dong = []
                continue
            sau_ra = True
            sp = l.sp
            tts = sp['tt'] if isinstance(sp['tt'], list) else [sp['tt']]
            mau = next((m.split() for m in tts if len(m.split()) == len(th)), None)
            if mau is None:
                continue
            w = sp.get('w', 16)
            dich = []
            for k, t in zip(mau, th):
                if k in ('s', 'n', 'b', 'u', 'y') or (k == 'x' and s not in ('zrst', 'mset', 'sftl', 'sftr')):
                    self._doc(t, l, self._dem(th[2]) if s in ('bmov', 'mean') and k == 's' and len(th) > 2 else 1)
                    if t.loai == 'tb' and hs.thiet_bi[t.pre]['kieu'] == 'word' and k == 's':
                        (self.w32 if w == 32 else self.w16)[t.key()].append(l.dong)
                        if s not in ('bmov', 'mean', 'modbus', 'noop'):
                            (self.doc32 if w == 32 else self.doc16)[t.key()].append(l)
            # ghi
            if s in ('out', 'set', 'rst', 'pls', 'plf', 'alt'):
                t = th[0]
                self._ghi(t, l, s)
                if s == 'out' and len(th) == 2:
                    self._doc(th[1], l)
                if s in ('pls', 'plf') and t.loai == 'tb':
                    self.bit_suon.add(t.key())
                if s == 'alt':
                    self._doc(t, l)
                dich = [t.key()] if t.loai in ('tb', 'bitw') else []
            elif s in ('tmr', 'tmr_a', 'cnt', 'cnt_d'):
                self._ghi(th[0], l, s)
                dich = [th[0].key()]
            elif s in ('mov', 'add', 'sub', 'wand', 'wor', 'wxor', 'cml', 'flt', 'int', 'wtd'):
                d = th[-1]
                dem = 2 if (w == 32 or s == 'wtd' or (s == 'flt' and not sp.get('w') == 32)) else 1
                self._ghi(d, l, s, dem)
                if d.loai == 'tb' and hs.thiet_bi.get(d.pre, {}).get('kieu') == 'word':
                    (self.ghi32 if dem == 2 else self.ghi16)[d.key()].append(l)
                    if dem == 2:
                        self.w32[d.key()].append(l.dong)
                    elif s == 'mov' and th[0].loai == 'hang':
                        self.w16_hang[d.key()].append(l.dong)
                    else:
                        self.w16[d.key()].append(l.dong)
                dich = [d.key()]
            elif s in ('mul', 'div'):
                d = th[-1]
                dem = 4 if w == 32 and not sp.get('f') else 2
                self._ghi(d, l, s, dem)
                if d.loai == 'tb' and w == 16 and not sp.get('f'):
                    if s == 'mul':
                        self.ghi32[d.key()].append(l)
                    else:
                        self.ghi16[d.key()].append(l)
                        self.du_div[(d.pre, d.n + 1)] = l
                if d.loai == 'tb':
                    self.w32[d.key()].append(l.dong)
                dich = [d.key()]
            elif s in ('inc', 'dec', 'neg'):
                self._doc(th[0], l)
                self._ghi(th[0], l, s, 2 if w == 32 else 1)
                if th[0].loai == 'tb':
                    (self.w32 if w == 32 else self.w16)[th[0].key()].append(l.dong)
                dich = [th[0].key()]
            elif s in ('bmov', 'fmov'):
                self._ghi(th[1], l, s, self._dem(th[2]) * (2 if w == 32 else 1) if self._dem(th[2]) else None)
                dich = [th[1].key()]
            elif s in ('zrst', 'mset'):
                a, b = th
                if a.loai == 'tb' and b.loai == 'tb' and a.pre == b.pre and b.n >= a.n:
                    self._ghi(a, l, s, b.n - a.n + 1)
                else:
                    self._ghi(a, l, s, None)
            elif s == 'xch':
                for t in th:
                    self._doc(t, l)
                    self._ghi(t, l, s, 2 if w == 32 else 1)
            elif s in ('cmp', 'zcp'):
                self._ghi(th[-1], l, s, 3)
                dich = [th[-1].key()]
            elif s == 'mean':
                self._ghi(th[1], l, s, 2 if w == 32 else 1)
            elif s in ('sftl', 'sftr'):
                self._doc(th[0], l, self._dem(th[3]) or 1)
                self._ghi(th[1], l, s, self._dem(th[2]))
            elif s == 'modbus':
                for k, t in zip(mau, th):
                    if k in ('d', 'o'):
                        self._ghi(t, l, s, None if t.loai == 'tb' else 1)
            elif s in ('drva', 'drvi', 'plsv', 'zrn', 'stop'):
                for t in th:
                    if t.loai == 'tb' and t.pre == 'Y':
                        self.y_xung[t.ten()].append(l)
                        self.doc.pop(t.key(), None)
            elif s == 'noop':
                for k, t in zip(mau, th):
                    if k in ('d', 'o') or (k == 'x' and t.loai == 'tb' and hs.thiet_bi.get(t.pre, {}).get('kieu') == 'word'):
                        self._ghi(t, l, s, None)
            for dk in dich:
                self.phu_thuoc[dk].update(doc_dong)
            # trường hợp còn giữ kết quả (OUT … AND … OUT): giữ doc_dong
        # cờ hệ thống của trục xung coi như được ghi
        for y, info in hs.truc.items():
            for k in ('ban', 'vi_tri', 'dung'):
                if info.get(k):
                    t = pc.phan_tich_th(info[k], hs)
                    if t.loai == 'tb':
                        self.ghi[t.key()].append((0, 'he_thong', 'xung'))
                        self.ghi[(t.pre, t.n + 1)].append((0, 'he_thong', 'xung'))

    # ------------------------------------------------------------ 4. cuộn dây kép, timer trùng
    def kiem_cuon_kep(self):
        hs = self.hs
        out_cua = defaultdict(list)
        tmr_cua = defaultdict(list)
        set_cua = defaultdict(list)
        for i, l in enumerate(self.ds):
            s = pc.sim_cua(l)
            if not l.sp:
                continue
            if s == 'out' and l.th and l.th[0].loai in ('tb', 'bitw'):
                k = l.th[0].key() + ((l.th[0].bit,) if l.th[0].loai == 'bitw' else ())
                kieu = hs.thiet_bi[l.th[0].pre]['kieu']
                if kieu in ('timer', 'counter'):
                    tmr_cua[k].append(l)
                else:
                    out_cua[k].append((l, self.stl_cua.get(i)))
            elif s in ('tmr', 'tmr_a', 'cnt', 'cnt_d') and l.th:
                tmr_cua[l.th[0].key()].append(l)
            elif s in ('set', 'rst') and l.th and l.th[0].loai in ('tb', 'bitw'):
                set_cua[l.th[0].key()].append(l)
        for k, ds in out_cua.items():
            if len(ds) > 1:
                buoc = [b for _, b in ds]
                if all(b is not None for b in buoc) and len(set(buoc)) == len(buoc):
                    continue   # mỗi OUT ở một bước STL khác nhau: được phép
                ten = ds[0][0].th[0].ten()
                for l, _ in ds[1:]:
                    self.bao('LOI', 'CUON_KEP', l, 'Cuộn dây kép: %s đã OUT ở dòng %d. Chỉ lệnh viết SAU CÙNG có tác dụng. '
                             'Gộp điều kiện vào một chỗ, hoặc dùng M trung gian.' % (ten, ds[0][0].dong))
        for k, ds in tmr_cua.items():
            if len(ds) > 1:
                la_c = self.hs.thiet_bi.get(k[0], {}).get('kieu') == 'counter'
                for l in ds[1:]:
                    if la_c:
                        muc = 'CANH_BAO'
                        tb = ('%s đã được kích ở dòng %d (tổng %d chỗ). PLC nhớ trạng thái kích theo từng counter, nên chỗ đang OFF '
                              'xóa trạng thái của chỗ đang ON: counter có thể đếm sai (đếm mỗi vòng quét hoặc không đếm). '
                              'Chỉ chạy đúng nếu ngay trong vòng quét đó chương trình chuyển bước. An toàn hơn: gom về MỘT lệnh, điều kiện nối OR.' % (l.th[0].ten(), ds[0].dong, len(ds)))
                    else:
                        muc = 'LOI'
                        tb = ('%s đã chạy ở dòng %d. Chỗ nào điều kiện OFF sẽ XÓA timer mỗi vòng quét, nên timer không bao giờ '
                              'đếm xong. Mỗi timer chỉ chạy ở một chỗ: dùng số timer khác, hoặc gom điều kiện OR.' % (l.th[0].ten(), ds[0].dong))
                    self.bao(muc, 'TIMER_TRUNG', l, tb)
        for k, ds in set_cua.items():
            if k in out_cua and k[0] != 'S':
                l = ds[0]
                self.bao('CANH_BAO', 'TRON_OUT_SET', l, '%s vừa dùng OUT (dòng %d) vừa dùng SET/RST: OUT sẽ ghi đè mỗi vòng quét.'
                         % (l.th[0].ten(), out_cua[k][0][0].dong))

    # ------------------------------------------------------------ 5. chồng lấn 32 bit
    def kiem_32bit(self):
        hs = self.hs
        da = set()
        for (pre, n), dongs in self.w32.items():
            if hs.la_he_thong(pre, n) or hs.thiet_bi.get(pre, {}).get('he_thong'):
                continue
            ke = (pre, n + 1)
            if ke in self.w32 and (pre, n + 1) not in da:
                l = self._lenh_dong(self.w32[ke][0])
                self.bao('CANH_BAO', 'CHONG_32BIT', l, '%s và %s đều dùng như số 32 bit nhưng chồng lên nhau '
                         '(%s chiếm %s–%s). Đặt các biến 32 bit cách nhau ít nhất 2 ô.'
                         % (pc.ten_tb(pre, n), pc.ten_tb(pre, n + 1), pc.ten_tb(pre, n), pc.ten_tb(pre, n), pc.ten_tb(pre, n + 1)))
                da.add(ke)
            if ke in self.w16:
                l = self._lenh_dong(self.w16[ke][0])
                self.bao('CANH_BAO', 'CHONG_32BIT', l, '%s là nửa cao của số 32 bit %s (dòng %d) nhưng lại được dùng riêng như số 16 bit.'
                         % (pc.ten_tb(pre, n + 1), pc.ten_tb(pre, n), dongs[0]))
        # đọc 16 bit một ô đang chứa số 32 bit
        for k, ls in self.doc16.items():
            if k in self.ghi32 and k not in self.ghi16 and not hs.la_he_thong(*k):
                g = self.ghi32[k][0]
                for l in ls[:1]:
                    self.bao('CANH_BAO', 'DOC_16_SO_32', l, '%s chứa số 32 bit (do %s ở dòng %d ghi) nhưng %s đọc như số 16 bit: '
                             'chỉ lấy nửa thấp, sai khi số vượt 32767. Dùng lệnh 32 bit (D…).'
                             % (pc.ten_tb(*k), g.ma, g.dong, l.ma))
        # đọc 32 bit một ô mà nửa cao là SỐ DƯ của DIV 16 bit
        for k, ls in self.doc32.items():
            cao = (k[0], k[1] + 1)
            if cao in self.du_div and k in self.ghi16:
                dv = self.du_div[cao]
                self.bao('CANH_BAO', 'DOC_32_SO_16', ls[0], '%s đọc %s như số 32 bit, nhưng %s là thương của %s 16 bit (dòng %d) '
                         'và %s là SỐ DƯ: kết quả sai. Dùng DDIV, hoặc đọc 16 bit.'
                         % (ls[0].ma, pc.ten_tb(*k), pc.ten_tb(*k), dv.ma, dv.dong, pc.ten_tb(*cao)))
        # DMUL / lệnh 32 bit đọc số chỉ được ghi 16 bit
        for l in self.ds:
            if not l.sp or l.sp.get('w') != 32 or l.sp.get('f') or l.sp['sim'] not in ('mul', 'div', 'add', 'sub', 'mov', 'cmp_ld', 'cmp_and', 'cmp_or'):
                continue
            for t in l.th[:-1] if not l.sp['sim'].startswith('cmp') else l.th:
                if t.loai != 'tb' or hs.thiet_bi.get(t.pre, {}).get('kieu') != 'word' or hs.la_he_thong(t.pre, t.n):
                    continue
                g = self.ghi.get(t.key(), [])
                cao = self.ghi.get((t.pre, t.n + 1), [])
                if g and not cao and (t.key() in self.w16 or t.key() in self.w16_hang) and t.key() not in self.w32:
                    self.bao('CANH_BAO', 'DMUL_16BIT', l, '%s dùng %s như số 32 bit (%s–%s), nhưng %s chỉ được ghi bằng lệnh 16 bit; '
                             '%s chứa rác. Dùng lệnh 16 bit (MUL thay DMUL) hoặc ghi bằng DMOV.'
                             % (l.ma, t.ten(), t.ten(), pc.ten_tb(t.pre, t.n + 1), t.ten(), pc.ten_tb(t.pre, t.n + 1)))

    def _lenh_dong(self, dong):
        for l in self.ds:
            if l.dong == dong:
                return l
        return None

    # ------------------------------------------------------------ 6. lệnh cần sườn
    def kiem_suon(self):
        hs = self.hs
        co_quet_dau = {k for k, v in hs.co.items() if v == 'quet_dau'}
        dong_mach = []
        sau_ra = True
        for i, l in enumerate(self.ds):
            s = pc.sim_cua(l)
            if not s:
                continue
            if s in pc.LOAD and sau_ra:
                dong_mach = []
                sau_ra = False
            if s in pc.LOAD or s in pc.TIEP_DIEM or s == 'stl':
                dong_mach.append(l)
                continue
            if l.ma in pc.MA_KHONG_DK:
                sau_ra = True
                continue
            sau_ra = True
            sp = l.sp or {}
            can = sp.get('can_suon')
            if s in ('add', 'sub') and len(l.th) == 3 and l.th[2].loai == 'tb' and \
                    any(t.key() == l.th[2].key() for t in l.th[:2] if t.loai == 'tb'):
                can = True
            if not can or sp.get('chay_suon'):
                continue
            co_suon = any(x.ma in hs.lenh_suon for x in dong_mach) or any(
                t.loai == 'tb' and (t.raw in co_quet_dau or t.key() in self.bit_suon)
                for x in dong_mach for t in x.th)
            if not co_suon:
                self.bao('CANH_BAO', 'CAN_SUON', l, '%s chạy MỖI VÒNG QUÉT khi điều kiện còn ON (vài ms một lần). '
                         'Kích bằng tiếp điểm sườn (LDP/ANDP) hoặc bit PLS%s.'
                         % (l.ma, ', hoặc dùng %sP' % l.ma if hs.d.get('hau_to_p') and (l.ma + 'P') in hs.lenh else ''))

    # ------------------------------------------------------------ 7. đọc mà không ghi / ghi mà không đọc
    def kiem_doc_ghi(self):
        hs = self.hs
        io_keys = {r['_th'].key() for r in self.io if r['_th'].loai in ('tb', 'bitw')}
        da = set()
        for (pre, n), ds in sorted(self.doc.items(), key=lambda x: x[1][0][0]):
            tb = hs.thiet_bi.get(pre)
            if not tb or (pre, n) in self.ghi or (pre, n) in io_keys:
                continue
            if tb.get('chi_doc') or hs.la_he_thong(pre, n) or tb.get('he_thong'):
                continue
            ten = pc.ten_tb(pre, n)
            if ten in hs.co:
                continue
            l = self._lenh_dong(ds[0][0])
            kieu = tb['kieu']
            if tb.get('gia_tri_cua'):
                if (tb['gia_tri_cua'], n) in self.ghi:
                    continue
                self.bao('CANH_BAO', 'TIMER_KHONG_CHAY', l, '%s là giá trị của %s%d, nhưng không có lệnh nào chạy %s%d.'
                         % (ten, tb['gia_tri_cua'], n, tb['gia_tri_cua'], n))
                continue
            if kieu in ('timer', 'counter'):
                self.bao('CANH_BAO', 'TIMER_KHONG_CHAY', l, '%s được đọc nhưng không có lệnh nào chạy %s.' % (ten, ten))
                continue
            if pre in self.ghi_kxd:
                continue
            if kieu == 'nhan' or (pre, n) in da:
                continue
            da.add((pre, n))
            if hs.la_giu(pre, n):
                self.bao('GOI_Y', 'DOC_KHONG_GHI', l, '%s (vùng giữ) chỉ được đọc. Nếu là thông số HMI nhập, khai trong bảng I/O loại tham_so.' % ten)
            else:
                self.bao('CANH_BAO', 'DOC_KHONG_GHI', l, '%s được đọc nhưng không có lệnh nào ghi. Nếu HMI ghi vào thì khai trong '
                         'bảng I/O (loại hmi / tham_so); nếu không thì đây là lỗi.' % ten)
        for (pre, n), ds in self.ghi.items():
            if pre != 'M' and pre != 'HM':
                continue
            if (pre, n) in self.doc or (pre, n) in io_keys or hs.la_he_thong(pre, n):
                continue
            if any(k == 'xung' for _, _, k in ds):
                continue
            l = self._lenh_dong(ds[0][0])
            if ds[0][1] in ('CMP', 'ZCP', 'DCMP', 'DZCP', 'ZRST', 'MSET', 'SFTL', 'SFTR', 'ECMP', 'EZCP', 'DECMP', 'DEZCP'):
                continue
            self.bao('GOI_Y', 'GHI_KHONG_DOC', l, '%s được ghi nhưng không chỗ nào dùng tới.' % pc.ten_tb(pre, n))

    # ------------------------------------------------------------ 8. xung
    def kiem_xung(self):
        hs = self.hs
        chan = set(hs.d.get('ngo_ra_xung', []))
        for y, ds in self.y_xung.items():
            l = ds[0]
            dung_lam_xung = any(l2.sp['sim'] != 'stop' and l2.th and l2.th[-1 if hs.d.get('so_sanh') == 'xinje' else -2].ten() == y
                                for l2 in ds) or True
            if dung_lam_xung and hs.kieu_ra == 'role':
                self.bao('LOI', 'XUNG_RO_LE', l, '%s là model ngõ ra RƠ-LE, không phát xung được. Cần model transistor (T).' % hs.model)
            if hs.kieu_ra == 'hon_hop':
                self.bao('CANH_BAO', 'XUNG_RO_LE', l, 'Model %s ngõ ra hỗn hợp: kiểm tra manual xem %s có phải chân transistor không.'
                         % (hs.model, y))
        # chân xung (chân đầu tiên kiểu y) phải thuộc danh sách
        for l in self.ds:
            if not l.sp or l.sp['sim'] not in ('drva', 'drvi', 'plsv', 'zrn'):
                continue
            ys = [t for t in l.th if t.loai == 'tb' and t.pre == 'Y']
            if ys and chan and ys[0].ten() not in chan:
                self.bao('LOI', 'CHAN_XUNG', l, '%s không phải chân phát xung tốc độ cao của %s (chỉ %s).'
                         % (ys[0].ten(), self.hs.id, ', '.join(sorted(chan))))
            if ys and (ys[0].key() in self.ghi and any(k in ('out', 'set', 'rst') for _, _, k in self.ghi[ys[0].key()])):
                self.bao('LOI', 'CHAN_XUNG', l, '%s vừa phát xung vừa bị OUT/SET ở chỗ khác.' % ys[0].ten())
            # Xinje: lệnh chạy theo sườn, nên khóa khi trục đang bận
            if hs.d.get('so_sanh') == 'xinje' and l.sp['sim'] in ('drva', 'drvi') and ys:
                ban = hs.truc.get(ys[0].ten(), {}).get('ban')
                if ban and not self._dong_mach_co(l, ban):
                    self.bao('GOI_Y', 'XUNG_KHONG_KHOA', l, 'Nên thêm ANI %s (trục đang chạy) vào điều kiện để lệnh sau không chen lệnh trước.' % ban)

    def _dong_mach_co(self, lenh, ten):
        i = self.ds.index(lenh)
        j = i - 1
        while j >= 0:
            l = self.ds[j]
            s = pc.sim_cua(l)
            if any(t.raw == ten for t in l.th):
                return True
            if s in pc.LOAD:
                k = j - 1
                if k < 0 or pc.sim_cua(self.ds[k]) not in pc.LOAD | pc.TIEP_DIEM:
                    return False
            if s not in pc.LOAD | pc.TIEP_DIEM:
                return False
            j -= 1
        return False

    # ------------------------------------------------------------ 9. bảng I/O
    def kiem_io(self):
        if not self.io:
            self.bao('GOI_Y', 'IO', None, 'Chưa có bảng I/O (--io). Có bảng I/O thì kiểm được thêm: ngõ thừa/thiếu, dừng khẩn, thông số mất khi mất điện.')
            return
        hs = self.hs
        khai = {}
        for r in self.io:
            t = r['_th']
            if t.loai not in ('tb', 'bitw'):
                self.bao('CANH_BAO', 'IO', None, 'Bảng I/O: không hiểu địa chỉ "%s".' % r.get('dia_chi'))
                continue
            khai[t.key()] = r
            if t.pre == 'X' and t.key() not in self.doc:
                self.bao('GOI_Y', 'IO_THUA', None, 'Ngõ vào %s (%s) có trong bảng I/O nhưng chương trình không dùng.' % (t.ten(), r.get('ten', '')))
            if t.pre == 'Y' and t.key() not in self.ghi and t.ten() not in self.y_xung:
                self.bao('CANH_BAO', 'IO_THUA', None, 'Ngõ ra %s (%s) có trong bảng I/O nhưng chương trình không điều khiển.' % (t.ten(), r.get('ten', '')))
            if r['loai'] == 'tham_so' and not hs.la_giu(t.pre, t.n):
                self.bao('CANH_BAO', 'THAM_SO_KHONG_GIU', None, 'Thông số %s (%s) nằm ở vùng KHÔNG giữ khi mất điện: tắt máy là mất. '
                         'Xinje dùng HD/HM; FX3U dùng D200 trở lên.' % (t.ten(), r.get('ten', '')))
            if r['loai'] == 'ra' and t.pre != 'Y':
                self.bao('GOI_Y', 'IO', None, '%s khai loại "ra" nhưng không phải Y.' % t.ten())
        for (pre, n), ds in self.doc.items():
            if pre == 'X' and (pre, n) not in khai:
                self.bao('CANH_BAO', 'IO_THIEU', self._lenh_dong(ds[0][0]), '%s được dùng nhưng chưa có trong bảng I/O.' % pc.ten_tb(pre, n))
        for (pre, n), ds in self.ghi.items():
            if pre == 'Y' and (pre, n) not in khai and ds[0][0]:
                self.bao('CANH_BAO', 'IO_THIEU', self._lenh_dong(ds[0][0]), '%s được điều khiển nhưng chưa có trong bảng I/O.' % pc.ten_tb(pre, n))
        for y in self.y_xung:
            t = pc.phan_tich_th(y, hs)
            if t.key() not in khai:
                self.bao('CANH_BAO', 'IO_THIEU', self.y_xung[y][0], '%s (chân xung) chưa có trong bảng I/O.' % y)

    # ------------------------------------------------------------ 10. an toàn
    def _toi_duoc(self, goc, dich, gioi_han=6):
        """goc có phụ thuộc (trực tiếp hoặc gián tiếp) vào một trong dich không."""
        thay = {goc}
        bien = [goc]
        for _ in range(gioi_han):
            moi = []
            for k in bien:
                for d in self.phu_thuoc.get(k, ()):
                    if d in dich:
                        return True
                    if d not in thay:
                        thay.add(d)
                        moi.append(d)
            bien = moi
        return False

    def kiem_an_toan(self):
        if not self.io:
            return
        dk = {r['_th'].key() for r in self.io if 'dung_khan' in r['vai_tro']}
        at = {r['_th'].key() for r in self.io if 'an_toan' in r['vai_tro']} | dk
        if not dk:
            self.bao('CANH_BAO', 'DUNG_KHAN', None, 'Bảng I/O chưa có ngõ vào nào vai trò dung_khan. Máy có người đứng gần BẮT BUỘC '
                     'có nút dừng khẩn (đi dây cứng cắt nguồn cơ cấu nguy hiểm, PLC chỉ nhận tín hiệu để báo).')
            return
        for r in self.io:
            if 'dung_khan' in r['vai_tro'] and 'nc' not in r['vai_tro']:
                self.bao('CANH_BAO', 'DUNG_KHAN', None, '%s (dừng khẩn) nên dùng tiếp điểm thường đóng NC (ghi vai_tro nc): đứt dây cũng dừng máy.'
                         % r['_th'].ten())
        y_ghi = {k for k in self.ghi if k[0] == 'Y'}
        for k in sorted(y_ghi):
            r = next((x for x in self.io if x['_th'].key() == k), None)
            if r and 'khong_an_toan' in r['vai_tro']:
                continue
            if not self._toi_duoc(k, at):
                dong = self.ghi[k][0][0]
                self.bao('CANH_BAO', 'DUNG_KHAN', self._lenh_dong(dong),
                         '%s không phụ thuộc vào dừng khẩn / an toàn nào trong chương trình. Nếu cố ý (ví dụ đèn báo) '
                         'thì ghi vai_tro khong_an_toan cho %s trong bảng I/O.' % (pc.ten_tb('Y', k[1]), pc.ten_tb('Y', k[1])))


# ---------------------------------------------------------------- in kết quả
NHAN_MUC = {'LOI': 'LỖI', 'CANH_BAO': 'CẢNH BÁO', 'GOI_Y': 'GỢI Ý'}


def in_ket_qua(kq, hs, ten_file):
    print('=== SOÁT LỖI: %s ===' % ten_file)
    print('Hồ sơ: %s (mức tin cậy %s)%s' % (hs.ten, hs.d.get('muc_tin_cay', '?'),
                                             ('  |  model: %s, %s vào / %s ra' % (hs.model or 'không ghi', hs.so_vao or '?', hs.so_ra or '?')) if hs.model or hs.so_vao else ''))
    if hs.d.get('muc_tin_cay') != 'A':
        print('!! Hồ sơ mức %s: manual gốc hạn chế, kết quả chỉ để tham khảo, phải soát tay thêm và thử trên máy.' % hs.d.get('muc_tin_cay'))
    dem = {'LOI': 0, 'CANH_BAO': 0, 'GOI_Y': 0}
    for r in kq:
        dem[r['muc']] += 1
        vt = ('dòng %d' % r['dong']) if r['dong'] else 'chung'
        print('[%s] %s %s: %s' % (NHAN_MUC[r['muc']], vt, ('(%s)' % r['lenh']) if r['lenh'] else '', r['thong_bao']))
        print('        mã: %s' % r['ma'])
    print('--- Tổng: %d lỗi, %d cảnh báo, %d gợi ý' % (dem['LOI'], dem['CANH_BAO'], dem['GOI_Y']))
    if dem['LOI'] == 0 and dem['CANH_BAO'] == 0:
        print('Không có lỗi cú pháp/cấu trúc. Việc tiếp theo: chạy mô phỏng (mo_phong.py) để kiểm LOGIC.')
    return dem


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Soát lỗi chương trình PLC dạng danh sách lệnh.')
    ap.add_argument('file', nargs='?')
    ap.add_argument('--plc', help='id hồ sơ PLC, ví dụ xinje-xd, mitsubishi-fx3u, fx3u-trung-quoc-kw3u')
    ap.add_argument('--model', help='model PLC, ví dụ XD3-16T-E, FX3U-32MT/ES')
    ap.add_argument('--vao', type=int, help='số ngõ vào (khi model không có trong hồ sơ)')
    ap.add_argument('--ra', type=int, help='số ngõ ra')
    ap.add_argument('--io', help='bảng I/O dạng CSV')
    ap.add_argument('--json', action='store_true', help='in kết quả dạng JSON')
    ap.add_argument('--ds', action='store_true', help='liệt kê hồ sơ PLC')
    a = ap.parse_args()
    if a.ds:
        for i, t, m in pc.danh_sach_ho_so():
            print('%-28s mức %s  %s' % (i, m, t))
        return 0
    if not a.file or not a.plc:
        ap.print_help()
        return 2
    hs = pc.doc_ho_so(a.plc)
    hs.dat_model(a.model, a.vao, a.ra)
    if a.model and not hs.so_vao:
        print('!! Không nhận ra model "%s" trong hồ sơ. Thêm --vao N --ra M để kiểm địa chỉ X/Y.' % a.model)
    ds = pc.doc_chuong_trinh(pc.doc_file(a.file), hs)
    io = pc.doc_bang_io(a.io, hs) if a.io else []
    kq = KiemTra(hs, ds, io).chay()
    if a.json:
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return 1 if any(r['muc'] == 'LOI' for r in kq) else 0
    dem = in_ket_qua(kq, hs, a.file)
    return 1 if dem['LOI'] else 0


if __name__ == '__main__':
    sys.exit(main())
