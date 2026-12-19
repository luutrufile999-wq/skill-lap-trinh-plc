# -*- coding: utf-8 -*-
"""TẠO MÀN HÌNH HMI Xinje TouchWin Pro (dòng TS, file .xjp) từ file mô tả JSON.  (BẢN THỬ NGHIỆM)

Cách dùng:
    python tao_hmi_touchwin.py --mau <project-mau.xjp> --mo-ta hmi.json --ra <ra.xjp>
    python tao_hmi_touchwin.py --mau <project-mau.xjp> --xem      # liệt kê điều khiển mẫu tìm thấy

File MẪU là một project TouchWin Pro của CHÍNH NGƯỜI DÙNG (skill không phát hành file mẫu nào):
  - Tạo project mới đúng model màn (ví dụ TS2-700-Z-B), đúng PLC (Xinje XD) và đúng cổng.
  - Thêm số trang bằng số trang cần tạo (trang 1, 2, 3…).
  - Trên trang bất kỳ, đặt MỖI LOẠI một cái: Light key (nút đèn), Value input (nhập số),
    Value display (hiện số), Pilot lamp (đèn báo), Static text (chữ), Function key (phím chức năng),
    Rectangle (khung chữ nhật). Nên chọn ảnh nút kiểu phẳng (Button/Flat) để đổi màu được.
    Muốn có thanh báo lỗi: thêm một Multistatus light (đèn nhiều trạng thái).
  - Lưu project. Công cụ chép các điều khiển mẫu này, đổi vị trí, địa chỉ, chữ, màu.

File mô tả (JSON), ví dụ:
{
  "mau_nen": [232, 236, 241],
  "trang": [
    {"so": 1, "ten": "VAN HANH", "phan_tu": [
      {"loai": "khung", "x": 0, "y": 0, "w": 800, "h": 48, "mau": [30, 58, 95]},
      {"loai": "chu", "x": 12, "y": 4, "w": 400, "h": 40, "chu": "MÁY BĂNG TẢI", "co": 22, "mau": [255, 255, 255]},
      {"loai": "nut", "x": 18, "y": 238, "w": 130, "h": 52, "dia_chi": "M20", "kieu": "nhan", "chu": "CHẠY", "mau": [39, 174, 96]},
      {"loai": "nut", "x": 18, "y": 300, "w": 175, "h": 50, "dia_chi": "HM0", "kieu": "dao", "chu": "VỖ: TẮT", "chu_on": "VỖ: BẬT"},
      {"loai": "den", "x": 298, "y": 249, "d": 30, "dia_chi": "Y0", "mau_on": [39, 174, 96]},
      {"loai": "nhap", "x": 200, "y": 88, "w": 110, "h": 38, "dia_chi": "HD0", "min": 0.1, "max": 99.9, "so_nguyen": 2, "so_le": 1},
      {"loai": "hien_thi", "x": 136, "y": 90, "w": 150, "h": 44, "dia_chi": "HD20", "bit32": true, "so_nguyen": 8},
      {"loai": "chuyen_trang", "x": 8, "y": 426, "w": 254, "h": 48, "toi": 2, "chu": "CÀI ĐẶT"},
      {"loai": "bao_loi", "x": 8, "y": 372, "w": 784, "h": 46, "dia_chi": "D70",
       "thong_bao": ["", "DỪNG KHẨN đang nhấn", "Kẹt sản phẩm"]}
    ]}
  ]
}
  kieu nút: nhan (giữ thì ON, nhả OFF) | bat (Set ON) | tat (Set OFF) | dao (đảo trạng thái)
  "xac_nhan": true → hỏi lại trước khi bấm. Số: "dau": true = có dấu; "bit32": true = số 32 bit.
  Tọa độ tính từ góc trên trái màn hình (TS2-700: 800 x 480).

Chỉ hỗ trợ PLC Xinje XD/XL nối với màn (mã vùng nhớ RegType của Xinje).
SAU KHI TẠO: mở file .xjp bằng TouchWin Pro (bản sao, KHÔNG mở đè project đang mở), bấm Compile,
chạy Simulation để thử từng nút trước khi nạp xuống màn.
"""
import argparse
import copy
import json
import re
import sys
import zipfile

OX, OY = 150, 150          # gốc trang nằm ở (150,150) trên khung vẽ của TouchWin
REG = {"D": 0, "SD": 9, "TD": 10, "CD": 11, "HD": 13, "HSD": 14, "HTD": 15, "HCD": 16, "HSCD": 17,
       "FD": 18, "SFD": 19, "M": 20, "X": 21, "Y": 25, "S": 29, "SM": 30, "T": 31, "C": 32,
       "HM": 35, "HS": 36, "HT": 37, "HC": 38, "HSC": 39}
BIT_REG = {"M", "X", "Y", "S", "SM", "T", "C", "HM", "HS", "HT", "HC"}
WORD, DWORD = (4, 2), (8, 4)
SIGNED, UNSIGNED = 2, 3
ACT = {"bat": 0, "tat": 1, "dao": 2, "nhan": 3}
LOAI = {
    "Hmi.Units.Component.PilotLampBtn.PilotLampBtnControl": ("btn", "LB"),
    "Hmi.Units.Component.DigitalInput.DigitalInputControl": ("in", "DI"),
    "Hmi.Units.Component.DigitalDisplay.DigitalDisplayControl": ("disp", "DD"),
    "Hmi.Units.Component.PilotLamp.PilotLampControl": ("lamp", "LI"),
    "Hmi.Units.Component.StaticString.StaticStringControl": ("text", "ST"),
    "Hmi.Units.Component.FunctionKey.FunctionKeyControl": ("fkey", "FB"),
    "Hmi.Units.Component.GraphicRect.GRectangleControl": ("rect", "R"),
    "Hmi.Units.Component.MultiPilotLamp.MultiPilotLampControl": ("ml", "ML"),
}
BAT_BUOC = ["btn", "in", "disp", "lamp", "text", "fkey", "rect"]
FONT = "Arial"


def rgb(c):
    return "%d, %d, %d" % tuple(c)


def bgr(c):
    return c[0] | (c[1] << 8) | (c[2] << 16)    # COLORREF của Windows


def doc_json(z, ten):
    return json.loads(z.read(ten).decode("utf-8-sig"))


def dump(o):
    return b"\xef\xbb\xbf" + json.dumps(o, ensure_ascii=False, indent=2).encode("utf-8")


def tim_mau(z):
    mau = {}
    for ten in z.namelist():
        m = re.match(r"^PageScreens/(\d+)$", ten)
        if not m or int(m.group(1)) >= 20000:      # 2xxxx là cửa sổ hệ thống
            continue
        for s in doc_json(z, ten).get("shapes", []):
            t = s.get("$type", "").split(",")[0]
            if t in LOAI and LOAI[t][0] not in mau:
                mau[LOAI[t][0]] = s
    return mau


def phan_tich_dc(dc):
    m = re.match(r"^([A-Z]+)(\d+)$", dc.strip().upper())
    if not m or m.group(1) not in REG:
        raise SystemExit("Địa chỉ HMI không hỗ trợ: %s (dùng %s)" % (dc, ", ".join(sorted(REG))))
    pre, so = m.group(1), m.group(2)
    n = int(so, 8) if pre in ("X", "Y") else int(so)
    return pre, n


class TaoHMI:
    def __init__(self, mau):
        self.T = mau
        self.dem = {}
        self.links = []

    def _ten(self, prefix):
        n = self.dem.get(prefix, 0)
        self.dem[prefix] = n + 1
        return n

    def _place(self, p, x, y, w, h, page):
        X, Y = x + OX, y + OY
        p["Position"] = "%d, %d" % (X, Y)
        p["Size"] = "%d, %d" % (w, h)
        p["X"], p["Y"], p["Width"], p["Height"] = X, Y, w, h
        p["OutRectX"], p["OutRectY"], p["OutRectW"], p["OutRectH"] = X, Y, w, h
        p["WinNo"] = page

    def _new(self, kind, page, x, y, w, h, desc=""):
        if kind not in self.T:
            raise SystemExit("File mẫu thiếu điều khiển loại '%s'. Xem hướng dẫn tạo file mẫu (--help)." % kind)
        prefix = {"btn": "LB", "in": "DI", "disp": "DD", "lamp": "LI", "text": "ST", "fkey": "FB",
                  "rect": "R", "ml": "ML"}[kind]
        s = copy.deepcopy(self.T[kind])
        p = s["Property"]
        self._place(p, x, y, w, h, page)
        i = self._ten(prefix)
        n = "%s%d" % (prefix, i)
        s["Order"] = i
        p["CtrlName"] = n
        p["CtrlDescription"] = desc
        return s, p, n

    @staticmethod
    def _font(css, size, color):
        css["Fonts"]["Name"] = FONT
        css["Fonts"]["Size"] = float(size)
        css["Colors"] = bgr(color)

    @staticmethod
    def _var(v, ctrl, dc, so=False, bit32=False, dau=False):
        pre, n = phan_tich_dc(dc)
        vi = v["VarInfo"]
        vi["CtrlName"] = ctrl
        vi["RegType"] = REG[pre]
        vi["Addr"] = n
        if not so:
            if pre not in BIT_REG:
                raise SystemExit("%s không phải địa chỉ bit (nút/đèn cần M, X, Y, HM…)" % dc)
            vi["DataType"], vi["Count"], vi["DataFmt"] = 1, 1, 3
        else:
            if pre in BIT_REG:
                raise SystemExit("%s không phải thanh ghi (ô số cần D, HD…)" % dc)
            vi["DataType"], vi["Count"] = DWORD if bit32 else WORD
            vi["DataFmt"] = SIGNED if dau else UNSIGNED

    @staticmethod
    def _mau_anh(key, w, h, color):
        it = key["Item"]
        it["Width"], it["Height"] = w, h
        ic = it.get("ImageConfig")
        if ic:
            ic["Size"] = "%d, %d" % (w, h)
            if color is not None and ic.get("FillLayer") is not None:
                ic["FillLayer"]["BeginColor"] = rgb(color)
                ic["FillLayer"]["IsFillUsed"] = True

    # ---------------------------------------------------------------- phần tử
    def khung(self, pg, e):
        s, p, n = self._new("rect", pg, e["x"], e["y"], e["w"], e["h"])
        fill = e.get("mau", [255, 255, 255])
        line = e.get("vien")
        p["RotateCenter"] = {"X": e["x"] + OX + e["w"] // 2, "Y": e["y"] + OY + e["h"] // 2}
        p["CirDiameter"] = e.get("bo_goc", 8)
        p["Fill"]["UseFillin"] = True
        p["Fill"]["BackColor"] = bgr(fill)
        p["Fill"]["EndColor"] = bgr(fill)
        p["UseLine"] = line is not None
        p["Line"]["Color"] = bgr(line or fill)
        p["Line"]["Weight"] = 1
        return s

    def chu(self, pg, e):
        s, p, n = self._new("text", pg, e["x"], e["y"], e["w"], e["h"])
        p["Txt"]["DefaultText"] = [e["chu"]]
        p["Txt"]["ManualTxts"] = [e["chu"]]
        self._font(p["Css"], e.get("co", 14), e.get("mau", [0, 0, 0]))
        p["MinSize"] = "10, 10"
        return s

    def nut(self, pg, e):
        dc = e["dia_chi"]
        s, p, n = self._new("btn", pg, e["x"], e["y"], e["w"], e["h"], dc)
        self._var(p["StatusVar"], n, dc)
        self._var(p["WriteVar"], n, dc)
        p["Action"] = ACT[e.get("kieu", "nhan")]
        tat = e.get("mau", [41, 128, 185])
        bat = e.get("mau_on", [max(0, c - 60) for c in tat])
        self._mau_anh(p["StatusKeys"][0], e["w"], e["h"], tat)
        self._mau_anh(p["StatusKeys"][1], e["w"], e["h"], bat)
        t0 = e["chu"]
        t1 = e.get("chu_on", t0)
        p["Txt"]["DefaultText"] = [t0, t1]
        p["Txt"]["ManualTxts"] = [t0, t1]
        for c in p["Csses"]:
            self._font(c, e.get("co", 16), e.get("mau_chu", [255, 255, 255]))
        p["MinSize"] = "10, 10"
        if e.get("xac_nhan"):
            p["Perm"]["IsOperatecfm"] = True
        return s

    def den(self, pg, e):
        d = e.get("d", 30)
        s, p, n = self._new("lamp", pg, e["x"], e["y"], d, d, e["dia_chi"])
        self._var(p["StatusVar"], n, e["dia_chi"])
        self._mau_anh(p["StatusKeys"][0], d, d, e.get("mau", [170, 178, 186]))
        self._mau_anh(p["StatusKeys"][1], d, d, e.get("mau_on", [39, 174, 96]))
        p["Txt"]["IsTextVisble"] = False
        p["Txt"]["DefaultText"] = ["", ""]
        p["Txt"]["ManualTxts"] = ["", ""]
        return s

    @staticmethod
    def _fmt(act, bct):
        return "0" * act + ("." + "0" * bct if bct else "")

    def nhap(self, pg, e, hien_thi=False):
        kind = "disp" if hien_thi else "in"
        s, p, n = self._new(kind, pg, e["x"], e["y"], e["w"], e["h"], e["dia_chi"])
        b32, dau = e.get("bit32", False), e.get("dau", False)
        if hien_thi:
            self._var(p["ReadVar"], n, e["dia_chi"], True, b32, dau)
        else:
            for v in (p["WriteVar"], p["ReadVar"]):
                self._var(v, n, e["dia_chi"], True, b32, dau)
        act, bct = e.get("so_nguyen", 4), e.get("so_le", 0)
        p["Accuracy"]["Act"] = act
        p["Accuracy"]["Bct"] = bct
        p["FmtStr"] = self._fmt(act, bct)
        if not hien_thi:
            if "max" in e:
                p["IsWarnUpperUsed"] = True
                p["WarnUpper"]["Num"] = float(e["max"])     # đơn vị hiển thị; TouchWin tự đổi khi mở
            if "min" in e:
                p["IsWarnLowerUsed"] = True
                p["WarnLower"]["Num"] = float(e["min"])
        self._font(p["TextStyle"], e.get("co", 20), e.get("mau_chu", [0, 0, 0]))
        if p.get("Key"):
            self._mau_anh(p["Key"], e["w"], e["h"], e.get("mau", [255, 255, 255] if not hien_thi else [245, 247, 250]))
        return s

    def chuyen_trang(self, pg, e):
        s, p, n = self._new("fkey", pg, e["x"], e["y"], e["w"], e["h"], e.get("chu", ""))
        st = p["PressStates"][0]
        st["WinNo"] = e["toi"]
        st["Action"] = 2            # 2 = chuyển màn (0 là "màn khởi động")
        p["PressStates"] = [st]
        c0 = e.get("mau", [52, 73, 94])
        c1 = e.get("mau_on", [41, 128, 185])
        self._mau_anh(p["Keys"][0], e["w"], e["h"], c0)
        self._mau_anh(p["Keys"][1], e["w"], e["h"], c1)
        t = e.get("chu", "")
        p["Txt"]["DefaultText"] = [t, t]
        p["Txt"]["ManualTxts"] = [t, t]
        for c in p["Csses"]:
            self._font(c, e.get("co", 17), e.get("mau_chu", [255, 255, 255]))
        self.links.append((pg, n, e["toi"]))
        return s

    def bao_loi(self, pg, e):
        if "ml" not in self.T:
            raise SystemExit("File mẫu thiếu Multistatus light (cần cho thanh báo lỗi).")
        s, p, n = self._new("ml", pg, e["x"], e["y"], e["w"], e["h"], e["dia_chi"] + " bao loi")
        for r in p["ReadVarRefs"]:
            if r.get("VarInfo"):
                self._var(r, n, e["dia_chi"], True)
        tb = list(e["thong_bao"])
        k0 = p["StateConds"][0]["Key"]
        conds = []
        for i in range(len(tb)):
            c = copy.deepcopy(p["StateConds"][0])
            c["Id"] = i
            c["MovA"]["Num"] = float(i)
            c["MovA"]["Txt"] = str(i)
            c["Key"] = copy.deepcopy(k0)
            self._mau_anh(c["Key"], e["w"], e["h"], [255, 255, 255] if i == 0 else e.get("mau", [255, 64, 64]))
            self._font(c["Css"], e.get("co", 20), [0, 0, 0])
            conds.append(c)
        p["StateConds"] = conds
        p["StatusCnt"] = len(tb)
        er = p["ErrState"]
        er["Id"] = len(tb)
        er["Key"] = copy.deepcopy(k0)
        self._mau_anh(er["Key"], e["w"], e["h"], [255, 255, 255])
        self._font(er["Css"], e.get("co", 20), [0, 0, 0])
        txts = tb + [""]
        p["Txt"]["Count"] = len(txts)
        p["Txt"]["IsTextVisble"] = True
        p["Txt"]["DefaultText"] = list(txts)
        p["Txt"]["ManualTxts"] = list(txts)
        p["MinSize"] = "10, 10"
        return s

    def phan_tu(self, pg, e):
        loai = e.get("loai")
        f = {"khung": self.khung, "chu": self.chu, "nut": self.nut, "den": self.den,
             "nhap": self.nhap, "hien_thi": lambda pg_, e_: self.nhap(pg_, e_, True),
             "chuyen_trang": self.chuyen_trang, "bao_loi": self.bao_loi}.get(loai)
        if not f:
            raise SystemExit("Loại phần tử không hỗ trợ: %s" % loai)
        return f(pg, e)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description="Tạo màn hình TouchWin Pro từ file mô tả JSON (thử nghiệm).")
    ap.add_argument("--mau", required=True, help="project .xjp mẫu do người dùng tạo")
    ap.add_argument("--mo-ta", help="file mô tả màn hình .json")
    ap.add_argument("--ra", help="file .xjp sẽ tạo (khác file mẫu)")
    ap.add_argument("--xem", action="store_true", help="chỉ liệt kê điều khiển mẫu tìm thấy")
    a = ap.parse_args()
    zin = zipfile.ZipFile(a.mau)
    mau = tim_mau(zin)
    trang_co = sorted(int(m.group(1)) for m in (re.match(r"^PageScreens/(\d+)$", x) for x in zin.namelist())
                      if m and int(m.group(1)) < 20000)
    if a.xem or not a.mo_ta:
        print("Điều khiển mẫu tìm thấy:", ", ".join(sorted(mau)) or "(không có)")
        thieu = [k for k in BAT_BUOC if k not in mau]
        print("Còn thiếu:", ", ".join(thieu) if thieu else "không")
        print("Thanh báo lỗi (ml):", "có" if "ml" in mau else "không")
        print("Các trang người dùng có trong mẫu:", trang_co)
        return 0
    if not a.ra or a.ra == a.mau:
        raise SystemExit("Cần --ra là một file MỚI, không ghi đè file mẫu.")
    with open(a.mo_ta, encoding="utf-8-sig") as f:
        mt = json.load(f)
    tao = TaoHMI(mau)
    trang_moi = {}
    for tr in mt["trang"]:
        so = int(tr["so"])
        if so not in trang_co:
            raise SystemExit("File mẫu chưa có trang %d. Thêm đủ trang trong TouchWin rồi lưu lại." % so)
        shapes = [tao.phan_tu(so, e) for e in tr.get("phan_tu", [])]
        trang_moi[so] = (tr, shapes)
    ra = {}
    for so, (tr, shapes) in trang_moi.items():
        p = doc_json(zin, "PageScreens/%d" % so)
        p["shapes"] = shapes
        ten = tr.get("ten", "TRANG %d" % so)
        p["WinName"] = "[%05d]%s" % (so, ten)
        if mt.get("mau_nen"):
            p["pageConfig"]["cfg"]["CtxBgColor"] = rgb(mt["mau_nen"])
        used = {}
        for src, n, dst in tao.links:
            if dst == so:
                used.setdefault(str(src), []).append(n)
        p["UsedCtrls"] = used
        ra["PageScreens/%d" % so] = dump(p)
    zout = zipfile.ZipFile(a.ra, "w", zipfile.ZIP_DEFLATED)
    for info in zin.infolist():
        data = ra.get(info.filename) or zin.read(info.filename)
        zout.writestr(info, data)
    zout.close()
    for so, (tr, shapes) in sorted(trang_moi.items()):
        print("trang %d (%s): %d phần tử" % (so, tr.get("ten", ""), len(shapes)))
    print("-> %s" % a.ra)
    print("Việc tiếp theo: mở bản sao bằng TouchWin Pro, Compile, chạy Simulation thử từng nút.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
