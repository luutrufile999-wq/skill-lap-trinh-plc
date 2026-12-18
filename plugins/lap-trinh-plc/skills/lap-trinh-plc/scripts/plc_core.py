# -*- coding: utf-8 -*-
"""Lõi dùng chung: đọc hồ sơ PLC, đọc chương trình dạng danh sách lệnh (Instruction List),
phân tích toán hạng. Chỉ dùng thư viện chuẩn của Python (3.8 trở lên).

Không chạy trực tiếp file này. Dùng kiem_tra.py (soát lỗi) và mo_phong.py (chạy thử).
"""
import json
import os
import re

THU_MUC = os.path.dirname(os.path.abspath(__file__))
THU_MUC_HO_SO = os.path.join(os.path.dirname(THU_MUC), 'profiles')

TOAN_TU_SO_SANH = ['<>', '>=', '<=', '=', '>', '<']
FULLWIDTH = str.maketrans({'＝': '=', '＞': '>', '＜': '<', '（': '(', '）': ')', '；': ';', '　': ' '})


# ---------------------------------------------------------------- hồ sơ PLC
def _tron(cha, con):
    """Trộn hồ sơ con vào hồ sơ cha (con ghi đè). 'thiet_bi', 'lenh' trộn theo từng khóa."""
    kq = json.loads(json.dumps(cha))
    for k, v in con.items():
        if k in ('thiet_bi', 'lenh') and isinstance(v, dict):
            kq.setdefault(k, {}).update(v)
        elif k == 'bay_them':
            kq['bay'] = kq.get('bay', []) + v
        else:
            kq[k] = v
    return kq


def danh_sach_ho_so():
    out = []
    for f in sorted(os.listdir(THU_MUC_HO_SO)):
        if f.endswith('.json'):
            try:
                with open(os.path.join(THU_MUC_HO_SO, f), encoding='utf-8') as fh:
                    d = json.load(fh)
                out.append((d.get('id', f[:-5]), d.get('ten', ''), d.get('muc_tin_cay', '?')))
            except Exception as e:  # hồ sơ hỏng vẫn liệt kê để người dùng biết
                out.append((f[:-5], 'LỖI ĐỌC: %s' % e, '?'))
    return out


def _doc_dict(ten):
    p = ten if os.path.isfile(ten) else os.path.join(THU_MUC_HO_SO, ten + '.json')
    if not os.path.isfile(p):
        co = ', '.join(i for i, _, _ in danh_sach_ho_so())
        raise SystemExit('Không thấy hồ sơ PLC "%s". Có sẵn: %s' % (ten, co))
    with open(p, encoding='utf-8') as fh:
        d = json.load(fh)
    if d.get('ke_thua'):
        d = _tron(_doc_dict(d['ke_thua']), d)
    return d


def doc_ho_so(ten):
    """ten: id hồ sơ (ví dụ xinje-xd) hoặc đường dẫn file .json."""
    return HoSo(_doc_dict(ten))


class HoSo:
    def __init__(self, d):
        self.d = d
        self.id = d['id']
        self.ten = d.get('ten', self.id)
        self.thiet_bi = d['thiet_bi']
        self.bat_phan = set(d.get('bat_phan', []))
        self.lenh = {}
        self._mo_rong_lenh()
        self.tien_to = sorted(self.thiet_bi.keys(), key=len, reverse=True)
        self.co = d.get('co_dac_biet', {})
        self.truc = d.get('truc_xung', {})
        self.timer = d.get('timer', {})
        self.lenh_suon = set(d.get('lenh_suon', []))
        self.bay = [(re.compile(b['mau']), b['muc'], b['thong_bao']) for b in d.get('bay', [])]
        self.model = None
        self.so_vao = None
        self.so_ra = None
        self.kieu_ra = None

    # các biến thể: D (32 bit), P (chạy theo sườn), so sánh
    def _mo_rong_lenh(self):
        for ten, sp in self.d['lenh'].items():
            sp = dict(sp)
            sp.setdefault('w', 16)
            self.lenh[ten] = sp
            if sp.get('d'):
                s2 = dict(sp, w=32, d=False)
                self.lenh['D' + ten] = s2
                if sp.get('p'):
                    self.lenh['D' + ten + 'P'] = dict(s2, chay_suon=True)
            if sp.get('p'):
                self.lenh[ten + 'P'] = dict(sp, chay_suon=True)
        kieu = self.d.get('so_sanh', 'fx')
        for op in TOAN_TU_SO_SANH:
            for dau, sim in (('LD', 'cmp_ld'), ('AND', 'cmp_and'), ('OR', 'cmp_or')):
                self.lenh[dau + op] = {'tt': 's s', 'sim': sim, 'op': op, 'w': 16}
                if kieu == 'xinje':
                    self.lenh['D' + dau + op] = {'tt': 's s', 'sim': sim, 'op': op, 'w': 32}
                    self.lenh['E' + dau + op] = {'tt': 's s', 'sim': sim, 'op': op, 'w': 32, 'f': True}
                else:
                    self.lenh[dau + 'D' + op] = {'tt': 's s', 'sim': sim, 'op': op, 'w': 32}

    # ------------------------------------------------ model
    def dat_model(self, model=None, so_vao=None, so_ra=None):
        self.model = model
        if model:
            rx = self.d.get('model_regex')
            m = re.match(rx, model.upper()) if rx else None
            if m:
                key = '%s-%s' % (m.group('dong'), m.group('diem'))
                info = self.d.get('models', {}).get(key)
                if info:
                    self.so_vao, self.so_ra = info['vao'], info['ra']
                ra = m.groupdict().get('ra')
                self.kieu_ra = {'R': 'role', 'T': 'transistor', 'RT': 'hon_hop', 'S': 'triac'}.get(ra)
        if so_vao:
            self.so_vao = int(so_vao)
        if so_ra:
            self.so_ra = int(so_ra)

    # ------------------------------------------------ thiết bị
    def la_giu(self, pre, n):
        tb = self.thiet_bi.get(pre)
        if not tb:
            return False
        if tb.get('gia_tri_cua'):
            return self.la_giu(tb['gia_tri_cua'], n)
        if tb.get('giu'):
            return True
        for a, b in tb.get('giu_khoang', []):
            if a <= n <= b:
                return True
        return False

    def la_he_thong(self, pre, n):
        tb = self.thiet_bi.get(pre, {})
        if tb.get('he_thong'):
            return True
        tu = tb.get('he_thong_tu')
        return tu is not None and n >= tu

    def don_vi_timer_fx(self, n):
        for a, b, dv, giu in self.timer.get('khoang', []):
            if a <= n <= b:
                return dv, giu
        return 100, False


# ---------------------------------------------------------------- toán hạng
class TH:
    """Một toán hạng đã phân tích."""
    __slots__ = ('raw', 'loai', 'pre', 'n', 'bit', 'val', 'idx', 'kn', 'so')

    def __init__(self, raw):
        self.raw = raw
        self.loai = 'la'      # la | hang | tb (thiết bị) | bitw (bit trong word) | kn | nhan | long
        self.pre = None
        self.n = None
        self.bit = None
        self.val = None
        self.idx = None
        self.kn = None
        self.so = None        # chuỗi số như người viết (để in lại)

    def ten(self):
        if self.loai in ('tb', 'bitw', 'kn'):
            s = ten_tb(self.pre, self.n, self.so)
            if self.loai == 'bitw':
                s += '.%X' % self.bit
            if self.loai == 'kn':
                s = 'K%d%s' % (self.kn, s)
            return s
        return self.raw

    def key(self):
        return (self.pre, self.n)


def ten_tb(pre, n, so=None, bat_phan=('X', 'Y')):
    if pre in bat_phan:
        return '%s%o' % (pre, n)
    return '%s%d' % (pre, n)


_RE_KN = re.compile(r'^K(\d)([A-Z]+)(\d+)$')
_RE_TB = re.compile(r'^([A-Z]+)(\d+)(?:\.([0-9A-F]+))?(?:\[(.+)\])?$')
_RE_TB_FXIDX = re.compile(r'^([A-Z]+?)(\d+)([VZ]\d)$')


def phan_tich_th(raw, hs):
    t = TH(raw)
    s = raw.upper()
    # bỏ ghi chú dạng M2(btn_iogR) của bản xuất GX Works2
    m = re.match(r'^([^()]+)\(.*\)$', s)
    if m:
        s = m.group(1)
    t.raw = s
    # hằng số
    if re.match(r'^K-?\d+$', s):
        t.loai, t.val = 'hang', int(s[1:])
        return t
    if re.match(r'^E-?\d+(\.\d+)?([E][-+]?\d+)?$', s):
        t.loai, t.val = 'hang', float(s[1:])
        return t
    if re.match(r'^K-?\d+\.\d+$', s):
        t.loai, t.val = 'hang', float(s[1:])
        return t
    # K4M0 (FX)
    m = _RE_KN.match(s)
    if m and m.group(2) in hs.d.get('kn_bit', []):
        t.loai, t.kn, t.pre = 'kn', int(m.group(1)), m.group(2)
        t.so = m.group(3)
        t.n = _so(m.group(3), t.pre, hs)
        return t
    # thiết bị
    m = _RE_TB.match(s)
    if m:
        pre, so, bit, idx = m.group(1), m.group(2), m.group(3), m.group(4)
        if pre in hs.thiet_bi:
            t.pre, t.so = pre, so
            t.n = _so(so, pre, hs)
            kieu = hs.thiet_bi[pre]['kieu']
            if kieu == 'nhan':
                t.loai = 'nhan'
            elif kieu == 'long':
                t.loai = 'long'
            else:
                t.loai = 'tb'
            if bit is not None:
                t.loai, t.bit = 'bitw', int(bit, 16)
            if idx:
                t.idx = phan_tich_th(idx, hs)
            return t
    m = _RE_TB_FXIDX.match(s)
    if m and m.group(1) in hs.thiet_bi:
        t.pre, t.so = m.group(1), m.group(2)
        t.n = _so(t.so, t.pre, hs)
        t.loai = 'tb'
        t.idx = phan_tich_th(m.group(3), hs)
        return t
    if re.match(r'^H[0-9A-F]+$', s):
        t.loai, t.val = 'hang', int(s[1:], 16)
        if t.val > 0x7FFF and t.val <= 0xFFFF:
            pass
        return t
    if re.match(r'^0X[0-9A-F]+$', s):
        t.loai, t.val = 'hang', int(s[2:], 16)
        return t
    if re.match(r'^-?\d+$', s):           # số trần (một số phần mềm cho phép)
        t.loai, t.val = 'hang', int(s)
        return t
    return t


def _so(so, pre, hs):
    if pre in hs.bat_phan:
        if re.search(r'[89]', so):
            return -1                       # sai bát phân, báo ở kiem_tra
        return int(so, 8)
    return int(so)


# ---------------------------------------------------------------- chương trình
class Lenh:
    __slots__ = ('dong', 'ma', 'ops', 'th', 'ghi_chu', 'bo_qua', 'sp', 'goc')

    def __init__(self, dong, ma, ops, ghi_chu, goc):
        self.dong = dong
        self.ma = ma
        self.ops = ops
        self.th = []
        self.ghi_chu = ghi_chu
        self.bo_qua = set()
        self.sp = None
        self.goc = goc

    def __repr__(self):
        return 'dòng %d: %s %s' % (self.dong, self.ma, ' '.join(self.ops))


def doc_file(duong_dan):
    for enc in ('utf-8-sig', 'utf-16', 'cp1258', 'cp1252', 'latin-1'):
        try:
            with open(duong_dan, encoding=enc) as f:
                return f.read()
        except (UnicodeDecodeError, UnicodeError):
            continue
    raise SystemExit('Không đọc được file: ' + duong_dan)


def doc_chuong_trinh(text, hs):
    """Trả về danh sách Lenh. Mỗi dòng một lệnh. Ghi chú sau ';' hoặc '//'.
    Thêm '@bo-qua' hoặc '@bo-qua:MA1,MA2' trong ghi chú để tắt cảnh báo ở dòng đó."""
    ds = []
    for i, line in enumerate(text.splitlines(), 1):
        goc = line
        line = line.translate(FULLWIDTH)
        gc = ''
        for sep in (';', '//'):
            j = line.find(sep)
            if j >= 0:
                gc = line[j + len(sep):].strip()
                line = line[:j]
        line = line.strip()
        if not line:
            continue
        tok = line.split()
        # bỏ số bước ở đầu dòng (bản xuất có đánh số)
        if len(tok) > 1 and tok[0].isdigit() and re.match(r'^[A-Za-z]', tok[1]):
            tok = tok[1:]
        ma = tok[0].upper()
        ops = tok[1:]
        # "LD = D0 K5" -> "LD=" ; "LD= D0" giữ nguyên
        if ops and ops[0] in TOAN_TU_SO_SANH and (ma in ('LD', 'AND', 'OR') or ma[:-1] in ('LD', 'AND', 'OR')):
            ma += ops[0]
            ops = ops[1:]
        if re.match(r'^[PI]\d+$', ma) and not ops:
            l = Lenh(i, 'NHAN', [ma], gc, goc)
        else:
            l = Lenh(i, ma, ops, gc, goc)
        m = re.search(r'@bo-qua(?::([\w,]+))?', gc, re.I)
        if m:
            l.bo_qua = set((m.group(1) or '*').upper().split(','))
        l.th = [phan_tich_th(o, hs) for o in l.ops]
        l.sp = hs.lenh.get(ma)
        ds.append(l)
    return ds


# ---------------------------------------------------------------- nhóm lệnh
LOAD = {'ld', 'ldi', 'ldp', 'ldf', 'cmp_ld'}
TIEP_DIEM = {'and', 'ani', 'or', 'ori', 'andp', 'andf', 'orp', 'orf', 'cmp_and', 'cmp_or',
             'anb', 'orb', 'inv', 'mep', 'mef', 'mps', 'mrd', 'mpp'}
KHONG_DK = {'noop_ct', 'end', 'fend', 'sret', 'stle', 'next', 'mcr', 'nhan', 'stl', 'for'}
# lệnh không cần điều kiện (theo mã)
MA_KHONG_DK = {'GROUP', 'GROUPE', 'END', 'FEND', 'SRET', 'STLE', 'RET', 'NEXT', 'MCR', 'NHAN',
               'STL', 'FOR', 'EI', 'DI', 'IRET', 'NOP'}


def sim_cua(l):
    if l.ma == 'NHAN':
        return 'nhan'
    return l.sp['sim'] if l.sp else None


def doc_bang_io(duong_dan, hs):
    """Bảng I/O dạng CSV: dia_chi,ten,loai,vai_tro,ghi_chu
    loai: vao | ra | hmi | tham_so | noi_bo
    vai_tro (cách nhau bởi dấu |): dung_khan, nc, an_toan, bao_loi, 32bit"""
    import csv
    text = doc_file(duong_dan)
    rows = []
    rd = csv.DictReader(text.splitlines())
    for r in rd:
        r = {(k or '').strip().lower(): (v or '').strip() for k, v in r.items()}
        dc = r.get('dia_chi') or r.get('địa chỉ') or ''
        if not dc or dc.startswith('#'):
            continue
        t = phan_tich_th(dc, hs)
        r['_th'] = t
        r['loai'] = r.get('loai', '').lower()
        r['vai_tro'] = set(x.strip().lower() for x in r.get('vai_tro', '').replace(',', '|').split('|') if x.strip())
        rows.append(r)
    return rows
