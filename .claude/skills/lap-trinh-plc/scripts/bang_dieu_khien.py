# -*- coding: utf-8 -*-
"""BẢNG ĐIỀU KHIỂN ẢO: bấm nút, xem đèn, timer, bước máy chạy theo thời gian thật trên PLC ảo.

    python bang_dieu_khien.py chuong-trinh.txt --plc xinje-xd --io io.csv --kb kich-ban.kb
    python bang_dieu_khien.py chuong-trinh.txt --plc mitsubishi-fx3u --io io.csv --khong-mo

- Mở trang http://127.0.0.1:<cổng> trên trình duyệt (chỉ máy này truy cập được, không cần mạng).
- Dùng ĐÚNG PLC ảo của mo_phong.py, nên thấy gì trên bảng là đúng như lúc kiểm.
- Có --kb: lấy giá trị đặt sẵn (DAT trước KICH_BAN đầu tiên), MÔ HÌNH MÁY (cảm biến tự đổi theo ngõ ra),
  và phát lại từng kịch bản như xem phim.
- Tắt: nút "Tắt" trên trang, Ctrl+C ở cửa sổ lệnh, hoặc tự tắt sau 30 phút không ai mở trang.
"""
import argparse
import collections
import json
import os
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plc_core as pc  # noqa: E402
import mo_phong as mp  # noqa: E402
import truc_quan as tq  # noqa: E402
import bao_cao_html as bc  # noqa: E402
from bat_dau import PHIEN_BAN  # noqa: E402

TOC_DO = [0.1, 0.25, 0.5, 1, 2, 5, 10]
TU_TAT_SAU_S = 30 * 60
TOI_DA_THAY_DOI = 60000


class PhienMoPhong:
    """PLC ảo chạy theo đồng hồ thật, an toàn khi nhiều luồng gọi (mọi thứ đi qua self.khoa)."""

    def __init__(self, hs, ds, tin_hieu, cai, chung, mo_hinh):
        self.hs, self.ds, self.tin_hieu = hs, ds, tin_hieu
        self.theo_ten = {t.ten: t for t in tin_hieu}
        self.cai, self.chung, self.mo_hinh = cai, chung, mo_hinh
        self.khoa = threading.RLock()
        self.chay = True
        self.toc_do = 1.0
        self.mo_hinh_bat = bool(mo_hinh)
        self.phien = 0
        self.dung_han = False
        self.lan_cuoi_hoi = time.monotonic()
        self.cham_luc = -1e9
        self.khoi_dong_lai()

    # ------------------------------------------------------------ trạng thái
    def khoi_dong_lai(self):
        with self.khoa:
            self.phien += 1
            self.may = mp.MayAo(self.hs, self.ds, self.cai['quet'])
            self.cr = mp.ChayKichBan(self.hs, self.ds, self.cai, self.chung, self.mo_hinh)
            self.cr.mh_bat = self.mo_hinh_bat
            for r in self.mo_hinh:
                r['tu'], r['da'] = None, False
            for g in self.chung:
                g.lam(self.may)
            # ngõ vào thường đóng (dừng khẩn, rơ-le nhiệt…) mà kịch bản không đặt: bình thường = 1
            da_dat = {g.th.key() for g in self.chung}
            for t in self.tin_hieu:
                if t.nhom == 'vao' and t.kieu_nut == 'nc' and t.th.key() not in da_dat:
                    self.may.vao[t.th.key()] = True
                    self.may.b[t.th.key()] = True
            self.so_quet = 0
            self.nhan_luc = {}        # tên -> thời điểm PLC (ms) lúc bấm
            self.cho_nha = {}         # tên -> nhả khi thời gian PLC đạt mốc này (ms)
            self.vet = tq.Vet(self.tin_hieu, toi_da_moi_tin_hieu=10 ** 9)
            self.thay_doi = collections.deque(maxlen=TOI_DA_THAY_DOI)
            self.seq = 0
            self.mat_dien = []        # các lúc mất điện (ms)
            self._ghi()
            self.moc_thuc = time.monotonic()
            self.du_ms = 0.0

    def _ghi(self):
        for th, v in self.vet.ghi(self.may):
            self.seq += 1
            self.thay_doi.append((self.seq, self.may.t, th.ten, v))

    def _quet_mot(self):
        self.cr._quet(self.may)
        self.so_quet += 1
        for ten, den in list(self.cho_nha.items()):
            if self.may.t >= den:
                self._dat(ten, 0)
                del self.cho_nha[ten]
        self._ghi()

    def buoc_thoi_gian(self):
        """Gọi định kỳ: chạy số vòng quét tương ứng thời gian thật đã trôi × tốc độ."""
        with self.khoa:
            bay_gio = time.monotonic()
            if not self.chay:
                self.moc_thuc = bay_gio
                return
            self.du_ms += (bay_gio - self.moc_thuc) * 1000.0 * self.toc_do
            self.moc_thuc = bay_gio
            q = self.cai['quet']
            n = int(self.du_ms // q)
            self.du_ms -= n * q
            # mỗi nhịp chỉ chạy tối đa 40 ms để trang luôn bấm được; máy tính không theo kịp tốc độ
            # đã chọn thì PLC ảo chạy chậm lại (vẫn đúng logic) và trang báo "không theo kịp"
            het = time.perf_counter() + 0.04
            for _ in range(n):
                self._quet_mot()
                if time.perf_counter() > het:
                    self.du_ms = 0
                    self.cham_luc = bay_gio
                    break

    # ------------------------------------------------------------ lệnh từ trang
    def _dat(self, ten, gt):
        t = self.theo_ten.get(ten)
        hau_to = ':d' if t is not None and t.w == 32 and t.kieu == 'so' else ''
        mp.Gan('%s%s=%s' % (ten, hau_to, gt), self.hs).lam(self.may)

    @staticmethod
    def _kiem_gia_tri(t, gt):
        """Giá trị người dùng nhập: phải là số nguyên trong tầm của thanh ghi (bit: 0/1)."""
        if isinstance(gt, bool):
            gt = int(gt)
        if not isinstance(gt, (int, float)):
            s = str(gt).strip().replace(',', '.')
            try:
                gt = float(s)
            except ValueError:
                raise ValueError('%s: "%s" không phải là số' % (t.ten, gt))
        if gt != int(gt):
            raise ValueError('%s là thanh ghi số nguyên: nhập số không có phần lẻ (ví dụ 7, không phải %s)' % (t.ten, gt))
        gt = int(gt)
        if t.kieu == 'bit':
            if gt not in (0, 1):
                raise ValueError('%s là bit: chỉ nhận 0 hoặc 1' % t.ten)
        else:
            lo, hi = (-2147483648, 2147483647) if t.w == 32 else (-32768, 32767)
            if not lo <= gt <= hi:
                raise ValueError('%s là thanh ghi %d bit: chỉ nhận từ %d tới %d' % (t.ten, t.w, lo, hi))
        return gt

    def lenh(self, d):
        with self.khoa:
            l = d.get('lenh')
            ten = d.get('ten')
            if l in ('dat', 'nhan', 'nha') and ten not in self.theo_ten:
                raise ValueError('Không có tín hiệu %s' % ten)
            if l == 'dat':
                self._dat(ten, self._kiem_gia_tri(self.theo_ten[ten], d.get('gt')))
                self.cho_nha.pop(ten, None)
                self._ghi()
            elif l == 'nhan':
                self._dat(ten, 1)
                self.nhan_luc[ten] = self.may.t
                self.cho_nha.pop(ten, None)
                self._ghi()
            elif l == 'nha':
                # bấm chuột rất nhanh vẫn giữ nút ít nhất NHAN_MS (mặc định 200 ms, như ngón tay thật và như
                # lệnh NHAN trong kịch bản), kể cả khi đang tạm dừng: nhả khi PLC ảo chạy tới mốc đó
                tu = self.nhan_luc.get(ten, -10 ** 9)
                het = tu + max(self.cai['nhan_ms'], 2 * self.cai['quet'])
                if self.may.t >= het:
                    self._dat(ten, 0)
                    self._ghi()
                else:
                    self.cho_nha[ten] = het
            elif l == 'chay':
                self.chay = True
                self.moc_thuc = time.monotonic()
            elif l == 'dung':
                self.chay = False
            elif l == 'buoc':
                n = max(1, min(10000, int(d.get('n', 1))))
                for _ in range(n):
                    self._quet_mot()
            elif l == 'toc_do':
                v = float(d.get('gt', 1))
                if v not in TOC_DO:
                    raise ValueError('Tốc độ không hợp lệ')
                self.toc_do = v
            elif l == 'mat_dien':
                for ten_cho in list(self.cho_nha):      # nút đang chờ nhả: nhả luôn
                    self._dat(ten_cho, 0)
                self.cho_nha.clear()
                vao = dict(self.may.vao)
                self.may.bat_nguon()
                self.may.vao = vao
                for k, v in vao.items():
                    self.may.b[k] = v
                self.mat_dien.append(self.may.t)
                self.cho_nha.clear()
                self._ghi()
            elif l == 'khoi_dong_lai':
                self.khoi_dong_lai()
            elif l == 'mo_hinh':
                self.mo_hinh_bat = bool(d.get('bat'))
                self.cr.mh_bat = self.mo_hinh_bat
                for r in self.mo_hinh:
                    r['tu'], r['da'] = None, False
            elif l == 'tat':
                self.dung_han = True
            else:
                raise ValueError('Không hiểu lệnh %s' % l)

    def trang_thai(self, sau, phien):
        with self.khoa:
            self.lan_cuoi_hoi = time.monotonic()
            lam_moi = phien != self.phien or (self.thay_doi and sau < self.thay_doi[0][0] - 1)
            if lam_moi:
                ds = [[s, t, ten, v] for s, t, ten, v in self.thay_doi]
                # gửi lại đầy đủ: lịch sử còn giữ + giá trị hiện tại
                lich_su = {}
                for s, t, ten, v in ds:
                    lich_su.setdefault(ten, []).append([t, v])
                for ten, v in self.vet.cuoi.items():
                    if ten not in lich_su:
                        lich_su[ten] = [[0, v]]
                thay = None
            else:
                thay = [[s, t, ten, v] for s, t, ten, v in self.thay_doi if s > sau] if sau < self.seq else []
                lich_su = None
            return {
                'phien': self.phien, 'seq': self.seq, 't': self.may.t, 'chay': self.chay, 'toc_do': self.toc_do,
                'mo_hinh': self.mo_hinh_bat, 'lam_moi': bool(lam_moi),
                'cham': time.monotonic() - self.cham_luc < 2, 'lich_su': lich_su, 'thay_doi': thay,
                'gia_tri': dict(self.vet.cuoi), 'mat_dien': self.mat_dien[-20:],
                'luu_y': list(self.may.canh_bao), 'su_kien': [[t, s] for t, s in self.may.su_kien[-10:]],
                'don_vi': {t.ten: tq.don_vi_timer(self.may, t) for t in self.tin_hieu if t.kieu == 'timer'},
            }


def tao_may_chu(phien, thong_tin, kich_ban_cache, cong):
    trang = tq.doc_tai_san('bang-dieu-khien.html')
    tai_san = {
        '/bieu-do.js': ('application/javascript', tq.doc_tai_san('bieu-do.js')),
        '/chung.css': ('text/css', tq.doc_tai_san('chung.css')),
    }

    class XuLy(BaseHTTPRequestHandler):
        server_version = 'BangDieuKhienPLC/' + PHIEN_BAN

        def log_message(self, *a):
            pass

        def _gui(self, ma, kieu, noi_dung):
            b = noi_dung.encode('utf-8') if isinstance(noi_dung, str) else noi_dung
            self.send_response(ma)
            self.send_header('Content-Type', kieu + '; charset=utf-8')
            self.send_header('Content-Length', str(len(b)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(b)

        def _json(self, d, ma=200):
            self._gui(ma, 'application/json', json.dumps(d, ensure_ascii=False, separators=(',', ':')))

        def _cung_may(self):
            # chặn trang web lạ gửi lệnh tới bảng (chỉ chấp nhận yêu cầu từ chính trang này)
            host = (self.headers.get('Host') or '').split(':')[0]
            if host not in ('127.0.0.1', 'localhost'):
                return False
            nguon = self.headers.get('Origin')
            if nguon and urllib.parse.urlparse(nguon).hostname not in ('127.0.0.1', 'localhost'):
                return False
            return True

        def do_GET(self):
            if not self._cung_may():
                return self._gui(403, 'text/plain', 'Chỉ dùng trên máy này.')
            u = urllib.parse.urlparse(self.path)
            q = urllib.parse.parse_qs(u.query)
            if u.path in ('/', '/index.html'):
                return self._gui(200, 'text/html', trang)
            if u.path in tai_san:
                k, nd = tai_san[u.path]
                return self._gui(200, k, nd)
            if u.path == '/api/thong-tin':
                return self._json(thong_tin)
            if u.path == '/api/trang-thai':
                try:
                    sau = int(q.get('sau', ['0'])[0])
                    ph = int(q.get('phien', ['0'])[0])
                except ValueError:
                    sau, ph = 0, 0
                return self._json(phien.trang_thai(sau, ph))
            if u.path.startswith('/api/kich-ban/'):
                try:
                    i = int(u.path.rsplit('/', 1)[1])
                    return self._json(kich_ban_cache(i))
                except (ValueError, IndexError) as e:
                    return self._json({'loi': str(e)}, 404)
            self._gui(404, 'text/plain', 'Không có trang này.')

        def do_POST(self):
            if not self._cung_may():
                return self._gui(403, 'text/plain', 'Chỉ dùng trên máy này.')
            if self.path != '/api/lenh':
                return self._gui(404, 'text/plain', 'Không có.')
            try:
                n = min(int(self.headers.get('Content-Length') or 0), 100000)
                d = json.loads(self.rfile.read(n).decode('utf-8') or '{}')
                phien.lenh(d)
            except (ValueError, TypeError, KeyError) as e:
                return self._json({'ok': False, 'loi': str(e)}, 400)
            return self._json({'ok': True})

    class MayChu(ThreadingHTTPServer):
        daemon_threads = True
        allow_reuse_address = os.name != 'nt'   # Windows: tránh 2 bảng cùng chiếm một cổng mà không báo

    for c in range(cong, cong + 30):
        try:
            return MayChu(('127.0.0.1', c), XuLy), c
        except OSError:
            continue
    raise OSError('Không mở được cổng nào từ %d tới %d' % (cong, cong + 29))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Bảng điều khiển ảo cho chương trình PLC.')
    ap.add_argument('file')
    ap.add_argument('--plc', required=True)
    ap.add_argument('--model')
    ap.add_argument('--vao', type=int)
    ap.add_argument('--ra', type=int)
    ap.add_argument('--io', help='bảng I/O CSV (tên nút, đèn, kiểu nút)')
    ap.add_argument('--kb', help='file kịch bản .kb (giá trị đặt sẵn, mô hình máy, phát lại kịch bản)')
    ap.add_argument('--cong', type=int, default=8686, help='cổng (mặc định 8686, bận thì thử cổng kế tiếp)')
    ap.add_argument('--khong-mo', action='store_true', help='không tự mở trình duyệt')
    a = ap.parse_args()

    hs = pc.doc_ho_so(a.plc)
    hs.dat_model(a.model, a.vao, a.ra)
    van_ban = pc.doc_file(a.file)
    ds = pc.doc_chuong_trinh(van_ban, hs)
    bang_io = pc.doc_bang_io(a.io, hs) if a.io else []
    tin_hieu = tq.chon_tin_hieu(hs, ds, bang_io, van_ban)
    kb_text = pc.doc_file(a.kb) if a.kb else ''
    if a.kb:
        cai, chung, mo_hinh, kbs = mp.doc_kich_ban(kb_text, hs)
    else:
        cai, chung, mo_hinh, kbs = {'quet': 10, 'nhan_ms': 200}, [], [], []
    phien = PhienMoPhong(hs, ds, tin_hieu, cai, chung, mo_hinh)

    cache = {}
    khoa_kb = threading.Lock()

    def kich_ban_cache(i):
        if not kbs:
            raise IndexError('Chưa có file kịch bản (--kb)')
        if i < 0 or i >= len(kbs):
            raise IndexError('Không có kịch bản số %d' % i)
        with khoa_kb:
            if 'tat_ca' not in cache:
                cache['tat_ca'] = bc.chay_kich_ban(hs, ds, kb_text, tin_hieu)[0]
        return cache['tat_ca'][i]

    thong_tin = {
        'phien_ban': PHIEN_BAN, 'file': os.path.basename(a.file), 'tieu_de': bc._tieu_de(van_ban, a.file),
        'plc': {'id': hs.id, 'ten': hs.ten, 'muc': hs.d.get('muc_tin_cay', '?'), 'model': hs.model},
        'tin_hieu': [t.mo_ta() for t in tin_hieu], 'quet_ms': cai['quet'], 'toc_do': TOC_DO,
        'co_mo_hinh': bool(mo_hinh), 'kich_ban': [k.ten for k in kbs],
        'mo_hinh': [x.split('#', 1)[0].strip()[len('MO_HINH'):].strip()
                    for x in kb_text.splitlines() if x.strip().upper().startswith('MO_HINH')],
    }
    may_chu, cong = tao_may_chu(phien, thong_tin, kich_ban_cache, a.cong)
    url = 'http://127.0.0.1:%d/' % cong
    luong = threading.Thread(target=may_chu.serve_forever, daemon=True)
    luong.start()
    print('BẢNG ĐIỀU KHIỂN ẢO đang chạy:', url)
    print('Chương trình: %s | %s%s | %d tín hiệu%s' % (
        os.path.basename(a.file), hs.ten, (' ' + hs.model) if hs.model else '', len(tin_hieu),
        (' | %d kịch bản, mô hình máy %s' % (len(kbs), 'có' if mo_hinh else 'không')) if a.kb else ''))
    print('Tắt: bấm "Tắt" trên trang, hoặc Ctrl+C ở đây. Tự tắt sau 30 phút không mở trang.')
    sys.stdout.flush()
    if not a.khong_mo:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        while not phien.dung_han:
            phien.buoc_thoi_gian()
            if time.monotonic() - phien.lan_cuoi_hoi > TU_TAT_SAU_S:
                print('Không ai mở trang 30 phút: tự tắt.')
                break
            time.sleep(0.02)
    except KeyboardInterrupt:
        pass
    may_chu.shutdown()
    print('Đã tắt bảng điều khiển.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
