# -*- coding: utf-8 -*-
"""CHUYỂN TÀI LIỆU MARKDOWN (.md) THÀNH TRANG HTML ĐẸP, tự chứa, không cần mạng, in ra PDF được.

    python trang_html.py du-an/may-ep/BAN-GIAO.md                 -> du-an/may-ep/BAN-GIAO.html
    python trang_html.py du-an/may-ep/HUONG-DAN-VAN-HANH.md --luu ra.html

Hỗ trợ: tiêu đề #..####, đoạn văn, danh sách - / 1., bảng |…|, trích dẫn >, **đậm**, *nghiêng*, `mã`,
khối mã ```, liên kết [chữ](địa chỉ), đường kẻ ---, ghi chú ẩn <!-- --> (bỏ đi), checklist "- [ ]".
"""
import argparse
import datetime
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import truc_quan as tq  # noqa: E402

CSS_TRANG = """
.trang { max-width: 1080px; margin: 0 auto; padding: 26px 30px 50px; background: #fff; min-height: 100vh; }
.trang h1 { font-size: 24px; margin: 4px 0 6px; }
.trang h2 { font-size: 18px; margin: 28px 0 10px; padding-bottom: 6px; border-bottom: 2px solid #e5e7eb; }
.trang h3 { font-size: 15.5px; margin: 18px 0 8px; }
.trang h4 { font-size: 14px; margin: 14px 0 6px; }
.trang p { margin: 8px 0; }
.trang ul, .trang ol { margin: 6px 0 10px; padding-left: 24px; }
.trang li { margin: 3px 0; }
.trang table { border-collapse: collapse; width: 100%; margin: 8px 0 12px; font-size: 13.5px; }
.trang th, .trang td { border: 1px solid #dfe3ea; padding: 6px 9px; text-align: left; vertical-align: top; }
.trang th { background: #f3f5f8; font-weight: 600; }
.trang tr:nth-child(even) td { background: #fbfcfd; }
.trang blockquote { margin: 10px 0; padding: 8px 14px; background: #f8fafc; border-left: 4px solid #94a3b8; color: #334155; }
.trang pre { background: #0f172a; color: #e2e8f0; padding: 12px 14px; border-radius: 8px; overflow-x: auto; font-size: 12.5px; }
.trang code { background: #f1f5f9; padding: 1px 5px; border-radius: 4px; font-size: 12.5px; }
.trang pre code { background: none; padding: 0; }
.trang hr { border: none; border-top: 1px solid #e5e7eb; margin: 18px 0; }
.trang .o-chon { display: inline-block; width: 13px; height: 13px; border: 1.5px solid #64748b; border-radius: 3px; margin-right: 6px; vertical-align: -2px; }
.trang .o-chon.da { background: #059669; border-color: #059669; }
.trang .chan-trang { margin-top: 30px; color: #94a3b8; font-size: 12px; border-top: 1px solid #eef0f3; padding-top: 10px; }
.trang .cho { background: #fef3c7; color: #92400e; font-weight: 700; padding: 0 4px; border-radius: 3px; }
.trang .chua-dien { background: #fee2e2; color: #991b1b; padding: 0 4px; border-radius: 3px; }
.thanh-in { position: sticky; top: 0; background: #0f172a; color: #e2e8f0; padding: 8px 16px; display: flex; gap: 10px; align-items: center; z-index: 3; }
.thanh-in .gian { flex: 1; }
@media print { .thanh-in { display: none; } .trang { padding: 0; } .trang h2 { break-after: avoid; } table, svg { break-inside: avoid; } }
"""


def _inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', lambda m: '<code>%s</code>' % m.group(1), s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'(?<![*\w])\*([^*\s][^*]*?)\*(?!\w)', r'<i>\1</i>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: '<a href="%s">%s</a>' % (m.group(2).replace('"', '%22'), m.group(1)), s)
    s = re.sub(r'&lt;(…|\.\.\.|[^&<>]{1,60}?)&gt;', lambda m: '<span class="chua-dien">&lt;%s&gt;</span>' % m.group(1), s)
    s = re.sub(r'\bCHỜ\b', '<span class="cho">CHỜ</span>', s)
    return s


def _o_bang(dong):
    return [c.strip() for c in dong.strip().strip('|').split('|')]


def md_sang_html(text, chen=None):
    """chen: dict tên_vị_trí -> html; vị trí đánh dấu trong md bằng dòng <!-- chen:ten -->."""
    chen = chen or {}
    text = re.sub(r'<!--\s*chen:(\w[\w-]*)\s*-->', lambda m: '\x00CHEN:%s\x00' % m.group(1), text)
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    ra = []
    dong = text.splitlines()
    i = 0
    while i < len(dong):
        l = dong[i]
        s = l.strip()
        m_chen = re.match(r'^\x00CHEN:(.+)\x00$', s)
        if m_chen:
            ra.append(chen.get(m_chen.group(1), ''))
            i += 1
            continue
        if not s:
            i += 1
            continue
        if s.startswith('```'):
            j = i + 1
            khoi = []
            while j < len(dong) and not dong[j].strip().startswith('```'):
                khoi.append(dong[j])
                j += 1
            ra.append('<pre><code>%s</code></pre>' % html.escape('\n'.join(khoi)))
            i = j + 1
            continue
        m = re.match(r'^(#{1,4})\s+(.*)$', s)
        if m:
            n = len(m.group(1))
            ra.append('<h%d>%s</h%d>' % (n, _inline(m.group(2)), n))
            i += 1
            continue
        if re.match(r'^-{3,}$', s):
            ra.append('<hr>')
            i += 1
            continue
        if s.startswith('|') and i + 1 < len(dong) and re.match(r'^\s*\|?\s*:?-{2,}', dong[i + 1]):
            dau = _o_bang(s)
            j = i + 2
            hang = []
            while j < len(dong) and dong[j].strip().startswith('|'):
                hang.append(_o_bang(dong[j]))
                j += 1
            b = ['<table><thead><tr>%s</tr></thead><tbody>' % ''.join('<th>%s</th>' % _inline(c) for c in dau)]
            for h in hang:
                h = (h + [''] * len(dau))[:len(dau)]
                b.append('<tr>%s</tr>' % ''.join('<td>%s</td>' % _inline(c) for c in h))
            b.append('</tbody></table>')
            ra.append(''.join(b))
            i = j
            continue
        if s.startswith('>'):
            j = i
            khoi = []
            while j < len(dong) and dong[j].strip().startswith('>'):
                khoi.append(dong[j].strip()[1:].strip())
                j += 1
            ra.append('<blockquote>%s</blockquote>' % '<br>'.join(_inline(x) for x in khoi))
            i = j
            continue
        if re.match(r'^([-*]|\d+\.)\s+', s):
            co_so = bool(re.match(r'^\d+\.', s))
            j = i
            muc = []
            while j < len(dong):
                t = dong[j]
                ts = t.strip()
                if re.match(r'^([-*]|\d+\.)\s+', ts) and (len(t) - len(t.lstrip())) < 2:
                    muc.append(re.sub(r'^([-*]|\d+\.)\s+', '', ts))
                elif ts and muc and (len(t) - len(t.lstrip())) >= 2:
                    muc[-1] += '\n' + ts
                else:
                    break
                j += 1
            the_ = 'ol' if co_so else 'ul'
            b = ['<%s>' % the_]
            for x in muc:
                dau_dong = x.split('\n')
                chinh = dau_dong[0]
                o = ''
                mm = re.match(r'^\[( |x|X)\]\s*(.*)$', chinh)
                if mm:
                    o = '<span class="o-chon%s"></span>' % (' da' if mm.group(1).lower() == 'x' else '')
                    chinh = mm.group(2)
                con = ''
                if len(dau_dong) > 1:
                    con = '<ul>%s</ul>' % ''.join('<li>%s</li>' % _inline(re.sub(r'^([-*]|\d+\.)\s+', '', y)) for y in dau_dong[1:])
                b.append('<li>%s%s%s</li>' % (o, _inline(chinh), con))
            b.append('</%s>' % the_)
            ra.append(''.join(b))
            i = j
            continue
        j = i
        doan = []
        while j < len(dong) and dong[j].strip() and not re.match(r'^(#{1,4}\s|\||>|```|([-*]|\d+\.)\s)', dong[j].strip()) \
                and '\x00CHEN' not in dong[j]:
            doan.append(dong[j].strip())
            j += 1
        if not doan:
            doan = [s]
            j = i + 1
        ra.append('<p>%s</p>' % '<br>'.join(_inline(x) for x in doan))
        i = j
    return '\n'.join(ra)


def trang(tieu_de, than, chan=''):
    from bat_dau import PHIEN_BAN
    return """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title><style>%s%s</style></head>
<body><div class="thanh-in"><b>%s</b><span class="gian"></span><button class="nut" onclick="window.print()">In / lưu PDF</button></div>
<div class="trang">%s
<div class="chan-trang">%s · Tạo bởi Bộ lập trình PLC bản %s · %s</div></div></body></html>""" % (
        html.escape(tieu_de), tq.doc_tai_san('chung.css'), CSS_TRANG, html.escape(tieu_de), than,
        chan, PHIEN_BAN, datetime.datetime.now().strftime('%d/%m/%Y %H:%M'))


def tieu_de_md(text, mac_dinh):
    m = re.search(r'^#\s+(.+)$', text, re.M)
    return m.group(1).strip() if m else mac_dinh


def chuyen_file(duong_dan, luu=None, chen=None):
    import plc_core as pc
    text = pc.doc_file(duong_dan)
    than = md_sang_html(text, chen)
    luu = luu or os.path.splitext(duong_dan)[0] + '.html'
    with open(luu, 'w', encoding='utf-8') as f:
        f.write(trang(tieu_de_md(text, os.path.basename(duong_dan)), than, os.path.basename(duong_dan)))
    return luu


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Chuyển tài liệu .md thành trang .html đẹp.')
    ap.add_argument('file')
    ap.add_argument('--luu')
    a = ap.parse_args()
    print('Đã tạo:', os.path.abspath(chuyen_file(a.file, a.luu)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
