# -*- coding: utf-8 -*-
"""BÁO CÁO MÔ PHỎNG TRỰC QUAN: một file .html mở bằng trình duyệt, không cần mạng.

    python bao_cao_html.py chuong-trinh.txt --plc xinje-xd --model XD3-16T-E --io io.csv --kb kich-ban.kb
    python bao_cao_html.py chuong-trinh.txt --plc mitsubishi-fx3u --kb kich-ban.kb --luu bao-cao.html

Gồm: kết quả soát lỗi, kết quả từng kịch bản, BIỂU ĐỒ THỜI GIAN của ngõ vào/ra, nút HMI, bước máy,
timer, counter, thanh ghi (rê chuột xem giá trị, kéo để phóng to), bảng tín hiệu, chương trình có tô dòng lỗi.
Mặc định lưu cạnh file chương trình: <tên>-bao-cao.html.
Mã thoát: 0 = không lỗi và mọi kịch bản đạt; 1 = còn lỗi / có kịch bản không đạt; 2 = lỗi file.
"""
import argparse
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plc_core as pc  # noqa: E402
import kiem_tra as kt  # noqa: E402
import mo_phong as mp  # noqa: E402
import truc_quan as tq  # noqa: E402
from bat_dau import PHIEN_BAN  # noqa: E402


def _tieu_de(van_ban, ten_file):
    for x in van_ban.splitlines()[:5]:
        x = x.strip()
        if x.startswith(';') or x.startswith('//'):
            s = x.lstrip(';/ ').strip()
            if len(s) > 8:
                return s
    return os.path.basename(ten_file)


def _gt_json(v):
    if isinstance(v, float):
        return round(v, 4)
    return v


def chay_kich_ban(hs, ds, kb_text, tin_hieu):
    cai, chung, mo_hinh, kbs = mp.doc_kich_ban(kb_text, hs)
    dong_kb = kb_text.splitlines()
    cr = mp.ChayKichBan(hs, ds, cai, chung, mo_hinh)
    ket_qua, gioi_han = [], []
    for kb in kbs:
        vet = tq.Vet(tin_hieu)
        giu = {}

        def nghe(may, vet=vet, giu=giu):
            giu['may'] = may
            vet.ghi(may)
        cr.nghe = nghe
        cr.moc = []
        muc = {'ten': kb.ten, 'dat': False, 'loi': None, 'loi_mo_phong': None, 'su_kien': []}
        try:
            may, loi = cr.chay(kb)
            muc['dat'] = not loi
            if loi:
                dong, lenh, sai = loi
                muc['loi'] = {'dong': dong, 'lenh': lenh, 't': may.t,
                              'sai': [{'mong': d.raw, 'ten': d.th.ten(), 'thuc_te': _gt_json(d.gia_tri(may))} for d in sai]}
        except mp.LoiMoPhong as e:
            may = giu.get('may')
            muc['loi_mo_phong'] = str(e)
        t_het = may.t if may else 0
        muc['t_het'] = t_het
        if may:
            muc['su_kien'] = [[t, s] for t, s in may.su_kien[-20:]]
            for m in may.canh_bao:
                if m not in gioi_han:
                    gioi_han.append(m)
        def chu_dong(dong):
            s = dong_kb[dong - 1].split('#', 1)[0].strip() if 0 < dong <= len(dong_kb) else ''
            return s
        muc['buoc'] = [{'dong': d, 'lenh': l, 'chu': chu_dong(d)} for d, l, _ in kb.buoc]
        muc['moc'] = [{'t': t, 'dong': d, 'lenh': l, 'chu': chu_dong(d)} for t, d, l in cr.moc]
        muc['du_lieu'] = {k: [[t, _gt_json(v) if not isinstance(v, list) else v] for t, v in arr]
                          for k, arr in vet.du_lieu.items()}
        ket_qua.append(muc)
    cr.nghe = None
    cr.moc = None
    return ket_qua, gioi_han


def tao_bao_cao(file, plc, model=None, vao=None, ra=None, io=None, kb=None, luu=None):
    hs = pc.doc_ho_so(plc)
    hs.dat_model(model, vao, ra)
    van_ban = pc.doc_file(file)
    ds = pc.doc_chuong_trinh(van_ban, hs)
    bang_io = pc.doc_bang_io(io, hs) if io else []
    kq = kt.KiemTra(hs, ds, bang_io).chay()
    dem = {'LOI': 0, 'CANH_BAO': 0, 'GOI_Y': 0}
    for r in kq:
        dem[r['muc']] += 1
    tin_hieu = tq.chon_tin_hieu(hs, ds, bang_io, van_ban)
    kich_ban, gioi_han = ([], [])
    if kb:
        kich_ban, gioi_han = chay_kich_ban(hs, ds, pc.doc_file(kb), tin_hieu)
    muc_dong = tq.danh_sach_lenh(ds, kq)
    chuong_trinh = [{'dong': i, 'goc': x.rstrip('\r'), 'muc': muc_dong.get(i, '')}
                    for i, x in enumerate(van_ban.splitlines(), 1)]
    du_lieu = {
        'phien_ban': PHIEN_BAN,
        'tao_luc': datetime.datetime.now().strftime('%d/%m/%Y %H:%M'),
        'file': os.path.basename(file),
        'tieu_de': _tieu_de(van_ban, file),
        'plc': {'id': hs.id, 'ten': hs.ten, 'muc': hs.d.get('muc_tin_cay', '?'), 'model': hs.model,
                'so_vao': hs.so_vao, 'so_ra': hs.so_ra},
        'kiem': {'dem': dem, 'ds': kq},
        'tin_hieu': [t.mo_ta() for t in tin_hieu],
        'kich_ban': kich_ban,
        'gioi_han': gioi_han,
        'chuong_trinh': chuong_trinh,
    }
    js = json.dumps(du_lieu, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    html = tq.doc_tai_san('bao-cao.html')
    html = html.replace('/*__CSS__*/', tq.doc_tai_san('chung.css'))
    html = html.replace('/*__BIEU_DO_JS__*/', tq.doc_tai_san('bieu-do.js').replace('</', '<\\/'))
    html = html.replace('/*__DU_LIEU__*/null', js)
    if not luu:
        goc = os.path.splitext(file)[0]
        luu = goc + '-bao-cao.html'
    os.makedirs(os.path.dirname(os.path.abspath(luu)), exist_ok=True)
    with open(luu, 'w', encoding='utf-8') as f:
        f.write(html)
    return luu, dem, kich_ban


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Tạo báo cáo mô phỏng trực quan (HTML).')
    ap.add_argument('file')
    ap.add_argument('--plc', required=True)
    ap.add_argument('--model')
    ap.add_argument('--vao', type=int)
    ap.add_argument('--ra', type=int)
    ap.add_argument('--io', help='bảng I/O CSV (để có tên tín hiệu và kiểm dừng khẩn)')
    ap.add_argument('--kb', help='file kịch bản .kb')
    ap.add_argument('--luu', help='đường dẫn file .html sẽ tạo')
    a = ap.parse_args()
    try:
        luu, dem, kbs = tao_bao_cao(a.file, a.plc, a.model, a.vao, a.ra, a.io, a.kb, a.luu)
    except (OSError, ValueError) as e:
        print('LỖI:', e)
        return 2
    dat = sum(1 for k in kbs if k['dat'])
    print('Đã tạo báo cáo:', os.path.abspath(luu))
    print('Soát lỗi: %d lỗi, %d cảnh báo, %d gợi ý | Mô phỏng: %d/%d kịch bản ĐẠT'
          % (dem['LOI'], dem['CANH_BAO'], dem['GOI_Y'], dat, len(kbs)))
    if not a.kb:
        print('(Chưa có --kb: báo cáo chỉ có kết quả soát lỗi, không có biểu đồ.)')
    return 0 if dem['LOI'] == 0 and dat == len(kbs) else 1


if __name__ == '__main__':
    sys.exit(main())
