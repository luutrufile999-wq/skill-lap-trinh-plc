/* BIỂU ĐỒ THỜI GIAN dùng chung cho báo cáo mô phỏng và bảng điều khiển ảo.
 * Không cần thư viện ngoài, vẽ bằng SVG.
 *
 * BieuDo.ve(khung, {
 *   tin_hieu: [{ten, nhan, nhom, kieu, don_vi, ...}],   // thứ tự hàng
 *   du_lieu: {ten: [[t_ms, v], ...]},                     // chỉ lưu lúc đổi
 *   t0, t1,                                               // khung thời gian đang xem (ms)
 *   t_het,                                                // thời điểm cuối có dữ liệu
 *   moc: [{t, chu, loai}],                                // vạch đánh dấu (bước kịch bản, mất điện…)
 *   t_loi,                                                // vạch đỏ chỗ không đạt
 *   con_tro,                                              // thời điểm con trỏ (ms) hoặc null
 *   rong_nhan: 230
 * })
 */
(function (g) {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  var CAO_BIT = 22, CAO_SO = 24, CAO_NHOM = 20, CAO_TRUC = 26, RONG_GT = 96;
  var MAU = {
    vao: '#2563eb', ra: '#d97706', hmi: '#7c3aed', tham_so: '#0891b2',
    buoc: '#059669', timer: '#db2777', counter: '#4f46e5', thanh_ghi: '#475569'
  };
  var TEN_NHOM = {
    vao: 'Ngõ vào (X)', ra: 'Ngõ ra (Y)', hmi: 'Nút / hiển thị HMI', tham_so: 'Thông số',
    buoc: 'Bước máy, trạng thái bên trong', timer: 'Timer', counter: 'Counter', thanh_ghi: 'Thanh ghi'
  };

  function el(ten, thuoc_tinh, cha) {
    var e = document.createElementNS(NS, ten);
    for (var k in thuoc_tinh) if (thuoc_tinh[k] !== undefined && thuoc_tinh[k] !== null) e.setAttribute(k, thuoc_tinh[k]);
    if (cha) cha.appendChild(e);
    return e;
  }
  function chu(cha, x, y, s, thuoc_tinh) {
    var t = el('text', Object.assign({ x: x, y: y }, thuoc_tinh || {}), cha);
    t.textContent = s;
    return t;
  }

  // giá trị tại thời điểm t (tìm nhị phân)
  function taiThoiDiem(mang, t) {
    if (!mang || !mang.length || t < mang[0][0]) return undefined;
    var lo = 0, hi = mang.length - 1;
    while (lo < hi) {
      var mid = (lo + hi + 1) >> 1;
      if (mang[mid][0] <= t) lo = mid; else hi = mid - 1;
    }
    return mang[lo][1];
  }

  function coThayDoi(mang) {
    if (!mang || mang.length < 2) return false;
    var dau = JSON.stringify(mang[0][1]);
    for (var i = 1; i < mang.length; i++) if (JSON.stringify(mang[i][1]) !== dau) return true;
    return false;
  }

  function dinhDangSo(v) {
    if (v === null || v === undefined) return '?';
    if (typeof v === 'number' && !Number.isInteger(v)) return (Math.round(v * 1000) / 1000).toString();
    return String(v);
  }

  function dinhDangGiaTri(th, v) {
    if (v === undefined) return '';
    if (v === null) return '?';
    if (th.kieu === 'bit') return v ? 'BẬT' : 'tắt';
    if (th.kieu === 'timer') {
      var dv = th.don_vi || 100;
      var s = (v[1] * dv / 1000).toFixed(dv >= 100 ? 1 : 2) + 's';
      if (v[2] !== null && v[2] !== undefined) s += ' / ' + (v[2] * dv / 1000).toFixed(dv >= 100 ? 1 : 2) + 's';
      return (v[0] ? '● ' : '') + s;
    }
    if (th.kieu === 'counter') {
      return (v[0] ? '● ' : '') + v[1] + (v[2] !== null && v[2] !== undefined ? ' / ' + v[2] : '');
    }
    return dinhDangSo(v);
  }

  function buocTruc(khoang_ms, rong_px) {
    var muc = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 30000, 60000, 120000, 300000, 600000];
    var can = khoang_ms / Math.max(2, rong_px / 90);
    for (var i = 0; i < muc.length; i++) if (muc[i] >= can) return muc[i];
    return muc[muc.length - 1];
  }

  function nhanThoiGian(ms, buoc) {
    if (buoc >= 60000) return (ms / 60000).toFixed(ms % 60000 ? 1 : 0) + 'ph';
    if (buoc >= 1000) return (ms / 1000).toFixed(0) + 's';
    if (buoc >= 100) return (ms / 1000).toFixed(1) + 's';
    return (ms / 1000).toFixed(2) + 's';
  }

  function ve(khung, o) {
    var hep = (khung.clientWidth || 900) < 720;          // điện thoại: thu cột tên, cột giá trị
    var rong = Math.max(hep ? 600 : 480, khung.clientWidth || 900);
    var RN = hep ? 150 : (o.rong_nhan || 230);
    var RGT = hep ? 72 : RONG_GT;
    var X0 = RN + RGT, X1 = rong - 12;
    var t0 = o.t0, t1 = Math.max(o.t1, o.t0 + 1);
    var tx = function (t) { return X0 + (t - t0) * (X1 - X0) / (t1 - t0); };

    // dựng danh sách hàng theo nhóm
    var hang = [], nhom_truoc = null, y = CAO_TRUC;
    o.tin_hieu.forEach(function (th) {
      if (th.nhom !== nhom_truoc) {
        hang.push({ nhom: th.nhom, y: y });
        y += CAO_NHOM;
        nhom_truoc = th.nhom;
      }
      var cao = th.kieu === 'bit' || th.kieu === 'timer' ? CAO_BIT : CAO_SO;
      hang.push({ th: th, y: y, cao: cao });
      y += cao;
    });
    var CAO = y + 6;

    var svg = el('svg', { width: rong, height: CAO, viewBox: '0 0 ' + rong + ' ' + CAO, 'class': 'bd-svg',
      'font-family': 'Segoe UI, Roboto, Arial, sans-serif', 'font-size': 12 });
    el('rect', { x: 0, y: 0, width: rong, height: CAO, fill: '#fff' }, svg);

    // trục thời gian
    var buoc = buocTruc(t1 - t0, X1 - X0);
    var truc = el('g', {}, svg);
    for (var tt = Math.ceil(t0 / buoc) * buoc; tt <= t1; tt += buoc) {
      var x = tx(tt);
      el('line', { x1: x, y1: CAO_TRUC - 6, x2: x, y2: CAO, stroke: '#eef0f3' }, truc);
      chu(truc, x, CAO_TRUC - 10, nhanThoiGian(tt, buoc), { 'text-anchor': x - X0 < 20 ? 'start' : (X1 - x < 20 ? 'end' : 'middle'), fill: '#6b7280', 'font-size': 11 });
    }
    el('line', { x1: X0, y1: CAO_TRUC - 4, x2: X1, y2: CAO_TRUC - 4, stroke: '#9ca3af' }, truc);

    // vùng sau t_het (chưa có dữ liệu)
    if (o.t_het !== undefined && o.t_het < t1) {
      el('rect', { x: Math.max(X0, tx(o.t_het)), y: CAO_TRUC - 4, width: X1 - Math.max(X0, tx(o.t_het)),
        height: CAO - CAO_TRUC + 4, fill: '#f8fafc' }, svg);
    }

    // mốc
    var g_moc = el('g', {}, svg);
    (o.moc || []).forEach(function (m) {
      if (m.t < t0 || m.t > t1) return;
      var x = tx(m.t);
      if (m.loai === 'mat_dien') {
        el('rect', { x: x - 2, y: CAO_TRUC - 4, width: 4, height: CAO - CAO_TRUC + 4, fill: '#fde68a' }, g_moc);
      } else {
        el('line', { x1: x, y1: CAO_TRUC - 4, x2: x, y2: CAO, stroke: m.loai === 'kiem' ? '#a7f3d0' : '#cbd5e1',
          'stroke-dasharray': '3 3' }, g_moc);
      }
      var tit = el('title', {}, el('rect', { x: x - 4, y: 0, width: 8, height: CAO, fill: 'transparent' }, g_moc));
      tit.textContent = nhanThoiGian(m.t, 10) + '  ' + m.chu;
    });
    if (o.t_loi !== undefined && o.t_loi !== null && o.t_loi >= t0 && o.t_loi <= t1) {
      var xl = tx(o.t_loi);
      el('line', { x1: xl, y1: CAO_TRUC - 4, x2: xl, y2: CAO, stroke: '#dc2626', 'stroke-width': 2 }, svg);
      var gan_cuoi = X1 - xl < 80;
      chu(svg, gan_cuoi ? xl - 4 : xl + 4, CAO_TRUC + 14, 'KHÔNG ĐẠT', { fill: '#dc2626', 'font-weight': 700, 'font-size': 11,
        'text-anchor': gan_cuoi ? 'end' : 'start' });
    }

    // các hàng
    hang.forEach(function (h) {
      if (h.nhom) {
        el('rect', { x: 0, y: h.y, width: rong, height: CAO_NHOM, fill: '#f1f5f9' }, svg);
        chu(svg, 8, h.y + 14, TEN_NHOM[h.nhom] || h.nhom, { fill: '#334155', 'font-weight': 700, 'font-size': 11.5 });
        return;
      }
      var th = h.th, mau = MAU[th.nhom] || '#475569';
      var mang = (o.du_lieu || {})[th.ten] || [];
      var gh = el('g', { 'data-ten': th.ten }, svg);
      el('line', { x1: 0, y1: h.y + h.cao, x2: rong, y2: h.y + h.cao, stroke: '#f1f5f9' }, gh);
      var tieuDe = el('title', {}, gh);
      tieuDe.textContent = th.ten + (th.nhan ? ' — ' + th.nhan : '') + (th.ghi_chu ? '\n' + th.ghi_chu : '') +
        (th.giu ? '\n(vùng giữ khi mất điện)' : '');
      chu(gh, 8, h.y + h.cao / 2 + 4, th.ten, { fill: mau, 'font-weight': 700, 'font-family': 'Consolas, monospace', 'font-size': 12 });
      var nh = th.nhan || '';
      var toi_da = Math.floor((RN - 70) / 6.3);
      if (toi_da < 4) toi_da = 0;
      if (nh.length > toi_da) nh = nh.slice(0, toi_da - 1) + '…';
      chu(gh, 66, h.y + h.cao / 2 + 4, nh, { fill: '#374151', 'font-size': 11.5 });
      // giá trị tại con trỏ
      var tc = (o.con_tro !== null && o.con_tro !== undefined) ? o.con_tro : o.t_het;
      var gt = taiThoiDiem(mang, tc);
      var s_gt = dinhDangGiaTri(th, gt);
      if (hep) s_gt = s_gt.split(' / ')[0];
      chu(gh, RN + RGT - 8, h.y + h.cao / 2 + 4, s_gt,
        { 'text-anchor': 'end', fill: (th.kieu === 'bit' && gt) ? mau : '#111827', 'font-size': 11.5,
          'font-family': 'Consolas, monospace', 'font-weight': (th.kieu === 'bit' && gt) ? 700 : 400 });

      if (!mang.length) return;
      var tEnd = Math.min(t1, o.t_het !== undefined ? o.t_het : t1);
      // các đoạn [ta, tb, v] trong khung
      var doan = [];
      for (var i = 0; i < mang.length; i++) {
        var ta = mang[i][0], tb = i + 1 < mang.length ? mang[i + 1][0] : tEnd;
        if (tb < t0 || ta > tEnd) continue;
        doan.push([Math.max(ta, t0), Math.min(tb, tEnd), mang[i][1]]);
      }
      if (!doan.length) return;
      var yTren = h.y + 4, yDuoi = h.y + h.cao - 4;
      if (th.kieu === 'bit' || th.kieu === 'timer') {
        var bit = function (v) { return th.kieu === 'timer' ? (v && v[0] ? 1 : 0) : (v ? 1 : 0); };
        // tô vùng ON
        doan.forEach(function (d) {
          if (bit(d[2])) el('rect', { x: tx(d[0]), y: yTren, width: Math.max(1, tx(d[1]) - tx(d[0])), height: yDuoi - yTren,
            fill: mau, 'fill-opacity': 0.16 }, gh);
        });
        // ramp giá trị timer
        if (th.kieu === 'timer') {
          var pts = [];
          doan.forEach(function (d) {
            var v = d[2]; if (!v) return;
            var r = v[2] ? Math.min(1, v[1] / v[2]) : 0;
            var yy = yDuoi - r * (yDuoi - yTren);
            pts.push(tx(d[0]) + ',' + yy, tx(d[1]) + ',' + yy);
          });
          if (pts.length) el('polyline', { points: pts.join(' '), fill: 'none', stroke: mau, 'stroke-opacity': 0.45, 'stroke-width': 1 }, gh);
        }
        var p = [];
        doan.forEach(function (d, k) {
          var yy = bit(d[2]) ? yTren : yDuoi;
          if (k === 0) p.push('M' + tx(d[0]) + ' ' + yy); else p.push('V' + yy);
          p.push('H' + tx(d[1]));
        });
        el('path', { d: p.join(''), fill: 'none', stroke: mau, 'stroke-width': 1.6 }, gh);
      } else {
        // dạng "bus": hộp chứa giá trị
        doan.forEach(function (d) {
          var xa = tx(d[0]), xb = tx(d[1]), v = d[2];
          var s = (th.kieu === 'counter' && v) ? String(v[1]) : dinhDangSo(v);
          var c = Math.min(4, (xb - xa) / 2);
          el('path', { d: 'M' + xa + ' ' + (h.y + h.cao / 2) + 'L' + (xa + c) + ' ' + yTren + 'H' + (xb - c) + 'L' + xb + ' ' +
            (h.y + h.cao / 2) + 'L' + (xb - c) + ' ' + yDuoi + 'H' + (xa + c) + 'Z',
            fill: (v === 0 || (v && v[1] === 0)) ? '#f8fafc' : '#eef2ff', stroke: mau, 'stroke-width': 1 }, gh);
          if (xb - xa > s.length * 7 + 8) chu(gh, (xa + xb) / 2, h.y + h.cao / 2 + 4, s,
            { 'text-anchor': 'middle', fill: '#111827', 'font-size': 11, 'font-family': 'Consolas, monospace' });
        });
      }
    });

    // con trỏ
    if (o.con_tro !== null && o.con_tro !== undefined && o.con_tro >= t0 && o.con_tro <= t1) {
      var xc = tx(o.con_tro), xn = Math.max(X0 + 30, Math.min(X1 - 30, xc));
      el('line', { x1: xc, y1: CAO_TRUC - 4, x2: xc, y2: CAO, stroke: '#111827', 'stroke-width': 1 }, svg);
      var nhan_ct = nhanThoiGian(o.con_tro, 10);
      el('rect', { x: xn - 30, y: 0, width: 60, height: 16, rx: 3, fill: '#111827' }, svg);
      chu(svg, xn, 12, nhan_ct, { 'text-anchor': 'middle', fill: '#fff', 'font-size': 11 });
    }
    // viền cột giá trị
    el('line', { x1: X0, y1: 0, x2: X0, y2: CAO, stroke: '#e5e7eb' }, svg);
    el('line', { x1: RN, y1: CAO_TRUC, x2: RN, y2: CAO, stroke: '#f1f5f9' }, svg);
    chu(svg, RN + 8, CAO_TRUC - 10, 'giá trị', { fill: '#9ca3af', 'font-size': 11 });

    khung.innerHTML = '';
    khung.appendChild(svg);
    return { X0: X0, X1: X1, t0: t0, t1: t1, xt: function (px) { return t0 + (px - X0) * (t1 - t0) / (X1 - X0); } };
  }

  g.BieuDo = { ve: ve, taiThoiDiem: taiThoiDiem, coThayDoi: coThayDoi, dinhDangGiaTri: dinhDangGiaTri,
    nhanThoiGian: nhanThoiGian, MAU: MAU, TEN_NHOM: TEN_NHOM };
})(window);
