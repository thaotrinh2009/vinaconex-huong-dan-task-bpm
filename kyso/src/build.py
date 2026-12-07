# -*- coding: utf-8 -*-
import base64, json, os, re, html, unicodedata
import content as C

HERE = os.path.dirname(os.path.abspath(__file__))
CIRC = '①②③④⑤⑥⑦⑧⑨⑩'

def L(vi, en, tag='span'):
    return f'<{tag} class="vi">{vi}</{tag}><{tag} class="en">{en}</{tag}>'

def LP(p, tag='span'):
    return L(p[0], p[1], tag)

def nodia(s):
    s = re.sub('<[^>]+>', ' ', s)
    s = unicodedata.normalize('NFD', s.replace('đ', 'd').replace('Đ', 'D'))
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()

def pins(s):
    return re.sub('[①-⑩]', lambda m: f'<i class="pin">{CIRC.index(m.group(0)) + 1}</i>', s)

_IMG = {}
def img_uri(key):
    if key not in _IMG:
        b = open(os.path.join(HERE, 'web', key + '.webp'), 'rb').read()
        _IMG[key] = 'data:image/webp;base64,' + base64.b64encode(b).decode()
    return _IMG[key]

def fig(key, cap=None):
    link = C.IMG_LINK.get(key)
    lk = (' · ' if cap else '') + f'<a href="{link}" target="_blank" rel="noopener">{L("Mở màn hình này ↗", "Open this screen ↗")}</a>' if link else ''
    cp = (LP(cap) if cap else '') + lk
    img_uri(key)
    from PIL import Image
    w, h = Image.open(os.path.join(HERE, 'web', key + '.webp')).size
    z = ' zoomshot' if w < 1300 else ''
    return (f'<figure class="shot{z}"><div class="win"><i></i><i></i><i></i></div><img data-k="{key}" width="{w}" height="{h}" alt="{key}" data-zoom>'
            f'<figcaption>{cp}</figcaption></figure>')

ROLE = {r['id']: r for r in C.ROLES}
ISS = {i['id']: i for i in C.ISSUES}
STEPN = {s['id']: s for s in C.STEPS}

# ---------- Lưu đồ swimlane ----------
def flow():
    W, LW, TOP = 1290, 150, 50
    lanes = [('LD', 'Người ký số', 'Signers'), ('CV', 'Người đề xuất', 'Requester'), ('SYS', 'Base tự động', 'Base automation')]
    lc = {'LD': '#1352d0', 'CV': '#ffb300', 'SYS': '#94a3b8'}
    LH = 124
    cols = [s['id'] for s in C.STEPS]
    CW = (W - LW) / len(cols)
    X = lambda i: LW + CW * i + CW / 2
    Y = {k[0]: TOP + LH * n + LH / 2 for n, k in enumerate(lanes)}
    H = TOP + LH * len(lanes) + 10
    NW = 136
    o = [f'<svg class="flow" viewBox="0 0 {W} {H}" role="img" aria-label="Luồng phiếu Ký số Yêu cầu vật tư">',
         '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="#94a3b8"/></marker>'
         '<marker id="arR" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="#ff3b5c"/></marker>'
         '<marker id="arB" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="#0047cc"/></marker>'
         '<marker id="arG" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="#16a34a"/></marker></defs>']
    for n, (k, vi, en) in enumerate(lanes):
        y = TOP + LH * n
        o.append(f'<rect x="0" y="{y}" width="{W}" height="{LH}" class="lane{n % 2}"/>')
        o.append(f'<rect x="0" y="{y}" width="5" height="{LH}" fill="{lc[k]}"/>')
        o.append(f'<text x="16" y="{y + LH / 2 + 5}" class="lt"><tspan class="vi">{vi}</tspan><tspan class="en">{en}</tspan></text>')
    for i, c in enumerate(cols):
        o.append(f'<a href="#{c}" class="colh"><text x="{X(i)}" y="22" text-anchor="middle" class="ch">{c}</text>'
                 f'<text x="{X(i)}" y="40" text-anchor="middle" class="cs"><tspan class="vi">{C.SHORT[c][0]}</tspan><tspan class="en">{C.SHORT[c][1]}</tspan></text></a>')
    def node(i, lane, vi, en, cls='n', w=NW):
        x, y = X(i), Y[lane]
        return (f'<a href="#{cols[i]}" class="nd"><rect x="{x - w / 2}" y="{y - 26}" width="{w}" height="52" rx="10" class="{cls}"/>'
                f'<text x="{x}" y="{y - 3}" text-anchor="middle" class="nt"><tspan class="vi">{vi[0]}</tspan><tspan class="en">{en[0]}</tspan></text>'
                f'<text x="{x}" y="{y + 14}" text-anchor="middle" class="nt2"><tspan class="vi">{vi[1]}</tspan><tspan class="en">{en[1]}</tspan></text></a>')
    def line(x1, y1, x2, y2, c='', m='ar', dash=False):
        return f'<path d="M{x1},{y1} L{x2},{y2}" class="ln {c}" marker-end="url(#{m})"{" stroke-dasharray=\"5 4\"" if dash else ""}/>'
    def lbl(x, y, vi, en, cls='ort', anc='middle'):
        return f'<text x="{x}" y="{y}" text-anchor="{anc}" class="lb {cls}"><tspan class="vi">{vi}</tspan><tspan class="en">{en}</tspan></text>'
    h = NW / 2
    o.append(node(0, 'CV', ('Mở quy trình', 'đọc lưu đồ'), ('Open process', 'read flow')))
    o.append(node(0, 'LD', ('Biết nhánh', 'mình ký'), ('Know your', 'branch'), 'n alt'))
    o.append(node(1, 'CV', ('Tạo phiếu', 'Phân loại · Dự án · file'), ('Create ticket', 'type · project · file')))
    o.append(node(2, 'CV', ('Nộp phiếu', 'bấm Hoàn thành'), ('Submit', 'press Hoàn thành')))
    o.append(node(3, 'SYS', ('AI đọc file', 'điền Bảng vật tư'), ('AI reads file', 'fills table'), 'n sys'))
    o.append(node(3, 'CV', ('Kiểm bảng AI', 'bấm Áp dụng'), ('Check AI table', 'press Áp dụng')))
    o.append(node(4, 'SYS', ('Rẽ 6 nhánh', 'tạo bản nháp ký'), ('Route 6 ways', 'create signing draft'), 'n sys'))
    o.append(node(4, 'CV', ('Trình ký', 'đặt ô ký · gửi'), ('Send to sign', 'place boxes · send')))
    o.append(node(5, 'LD', ('Ký số', 'lần lượt theo thứ tự'), ('E-sign', 'one after another'), 'n dec'))
    o.append(node(6, 'SYS', ('Lưu file đã ký', '→ Hoàn thành'), ('Store signed file', '→ Done'), 'n sys'))
    o.append(node(6, 'CV', ('Nhận kết quả', 'hoặc bổ sung'), ('Get result', 'or fix')))
    o.append(line(X(0) + h, Y['CV'], X(1) - h - 2, Y['CV'], 'or', 'arB'))
    o.append(line(X(1) + h, Y['CV'], X(2) - h - 2, Y['CV'], 'or', 'arB'))
    o.append(line(X(2) + 30, Y['CV'] + 27, X(3) - h + 4, Y['SYS'] - 10, 'or', 'arB'))
    o.append(lbl(X(2) + 44, Y['SYS'] + 4, 'file Phiếu YCVT', 'request file', 'ort', 'end'))
    o.append(line(X(3), Y['SYS'] - 27, X(3), Y['CV'] + 29, 'gr', 'arG', True))
    o.append(line(X(3) + h, Y['CV'] + 10, X(4) - h + 2, Y['SYS'] - 12, 'or', 'arB'))
    o.append(line(X(4), Y['SYS'] - 27, X(4), Y['CV'] + 29, 'gr', 'arG', True))
    o.append(lbl(X(4) + 8, Y['SYS'] - 40, 'bản nháp', 'draft', 'gt', 'start'))
    o.append(line(X(4) + 30, Y['CV'] - 27, X(5) - 30, Y['LD'] + 29, 'or', 'arB'))
    o.append(lbl(X(4) + h - 2, Y['LD'] + 40, 'Gửi hồ sơ ký', 'Send envelope', 'ort', 'end'))
    o.append(line(X(5) + 30, Y['LD'] + 27, X(6) - 20, Y['SYS'] - 29, 'gr', 'arG'))
    o.append(lbl(X(5) + 40, Y['LD'] + 52, 'Đã ký', 'Signed', 'gt', 'start'))
    o.append(line(X(6), Y['SYS'] - 27, X(6), Y['CV'] + 29, 'gr', 'arG', True))
    o.append(line(X(5) - 40, Y['LD'] - 6, X(2) + 40, Y['CV'] - 29, 'rj', 'arR', True))
    o.append(lbl(X(3), Y['LD'] - 14, 'Từ chối → bổ sung, nộp lại', 'Declined → fix, resubmit', 'rjt'))
    o.append('</svg>')
    return ''.join(o)

def short(t):
    return t.split('&')[0].split(' và ')[0].split(' một ')[0].split(' a ')[0][:24].strip()

# ---------- Ma trận ----------
def matrix():
    h = ['<div class="tblw"><table class="mx"><thead><tr><th>' + L('Vai trò', 'Role') + '</th>']
    for s in C.STEPS:
        h.append(f'<th><a href="#{s["id"]}" class="mxs" data-step="{s["id"]}">{s["id"]}</a><small>{LP(C.SHORT[s["id"]])}</small></th>')
    h.append('</tr></thead><tbody>')
    for r in C.ROLES:
        h.append(f'<tr><th><button class="mxr" data-role="{r["id"]}" style="--rc:{r["color"]}"><i></i>{LP(r["name"])}</button><small>{LP(r["desc"])}</small></th>')
        for s in C.STEPS:
            v = C.RMAP[s['id']].get(r['id'], '')
            sym = {'m': '●', 'p': '○', '': '·'}[v]
            tip = C.RDO.get(s['id'], {}).get(r['id'])
            tt = f' title="{html.escape(tip[0])}"' if tip else ''
            h.append(f'<td class="m{v}"{tt} style="--rc:{r["color"]}">{sym}</td>')
        h.append('</tr>')
    h.append('</tbody></table></div><p class="legend">● ' + L('làm chính', 'main') + ' &nbsp; ○ ' + L('phối hợp / xem', 'collaborate / view') + ' &nbsp; · ' + L('không tham gia', 'not involved') + '</p>')
    return ''.join(h)

def rail():
    o = ['<div class="rail">']
    for s in C.STEPS:
        who = ''.join(f'<span class="chip" style="--rc:{ROLE[k]["color"]}">{LP(ROLE[k]["short"])}</span>' for k, v in C.RMAP[s['id']].items() if v == 'm')
        o.append(f'<a class="rc" href="#{s["id"]}" data-step="{s["id"]}"><b>{s["id"]}</b><span class="rt">{LP(s["title"])}</span>'
                 f'<span class="ra">{LP(s["app"])} · {LP(s["dur"])}</span><span class="who">{who}</span><span class="rnote"></span></a>')
    o.append('</div>')
    return ''.join(o)

def jnav():
    rs = ''.join(f'<button class="jr" data-role="{r["id"]}" style="--rc:{r["color"]}"><i></i>{LP(r["short"])}<em>{sum(1 for s in C.STEPS if C.RMAP[s["id"]].get(r["id"]))}</em></button>' for r in C.ROLES)
    ss = ''.join(f'<a class="js" href="#{s["id"]}" data-step="{s["id"]}">{s["id"]}</a>' for s in C.STEPS)
    return (f'<div id="jnav"><div class="jrow"><span class="jl">{L("Vị trí", "Role")}</span>{rs}<button id="jnext">{L("Bước tiếp của tôi ↓", "My next step ↓")}</button></div>'
            f'<div class="jrow"><span class="jl">{L("Bước", "Step")}</span>{ss}<span id="jncur"></span></div></div>')

# ---------- Hướng dẫn từng bước ----------
def steps_html():
    o = []
    for s in C.STEPS:
        sid = s['id']
        roles = ''.join(f'<span class="chip" style="--rc:{ROLE[k]["color"]}">{LP(ROLE[k]["short"])}{" &nbsp;○" if v == "p" else ""}</span>' for k, v in C.RMAP[sid].items() if v)
        links = ''.join(f'<a href="{u}" target="_blank" rel="noopener">{LP(t)} ↗</a>' for t, u in s['links'])
        w5 = ''.join(f'<div><b>{LP(a)}</b><span>{LP(b)}</span></div>' for a, b in s['w5'])
        acts = []
        n = 0
        for (vi, en), key in s['acts']:
            if key == '__h':
                acts.append(f'<li class="ash" id="{sid}-{len(acts)}">{L(vi, en)}</li>')
                continue
            n += 1
            acts.append(f'<li><span class="an">{n}</span><div class="at">{pins(L(vi, en, "p"))}</div>' + (fig(key) if key else '') + '</li>')
        errs = ''.join(f'<li><a href="#{e}" class="isslink" data-iss="{e}">{LP(ISS[e]["q"])}</a></li>' for e in s['errs'])
        done = ''.join(f'<li>{LP(d)}</li>' for d in s['done'])
        rdo = ''.join(f'<p class="rdo" data-role="{k}" style="--rc:{ROLE[k]["color"]}"><b>{LP(ROLE[k]["short"])}</b> {L("ở bước này:", "here:")} {LP(v)}</p>' for k, v in C.RDO[sid].items())
        o.append(f'''<section class="step" id="{sid}" data-step="{sid}">
<header class="sh"><span class="sid">{sid}</span><h3>{LP(s["title"])}</h3></header>
<div class="pills">{roles}<span class="pill">{LP(s["app"])}</span><span class="pill">⏱ {LP(s["dur"])}</span></div>
<div class="lbar"><span>{L("Mở trên Base:", "Open on Base:")}</span>{links}</div>
<div class="rnote2">{rdo}<p class="rdo none">{L("Vai trò bạn chọn không tham gia bước này.", "Your role is not involved in this step.")}</p></div>
<div class="w5">{w5}</div>
<div class="ailine">✦ <b>{L("Dùng AI ở bước này", "Use AI here")}</b> — {LP(s["ai"])}</div>
<h4>{L("Cách làm", "How to")}</h4><ol class="acts">{"".join(acts)}</ol>
<div class="tri"><div><h5>{L("Sau đó", "Next")}</h5><p>{LP(s["after"])}</p></div>
<div><h5>{L("Lỗi hay gặp", "Common issues")}</h5><ul>{errs}</ul></div>
<div><h5>{L(f"Xong {sid} khi", f"{sid} is done when")}</h5><ul class="chk">{done}</ul></div></div>
</section>''')
    return ''.join(o)

# ---------- Lợi ích ----------
BEN = [
    ('a15_ai_bang_vat_tu', ('AI đọc Phiếu YCVT, điền sẵn Bảng vật tư', 'AI reads the request and fills the material table'),
     ('Không gõ lại từng dòng: tên, đơn vị, khối lượng, lũy kế, vị trí thi công lấy thẳng từ file.', 'No retyping: name, unit, quantity, cumulative, location come straight from the file.'),
     ('Chắc chắn', 'Certain'), ('Phiếu mẫu: 6/6 dòng điền đúng, ~1 phút', 'Sample: 6/6 rows correct, ~1 minute'), ('Gõ tay bảng vật tư vào hệ thống', 'Typing the table by hand')),
    ('a21_soan_ky_nguoi_ky', ('Đúng người ký theo từng dự án', 'The right signers for each project'),
     ('Người ký lấy từ danh mục Dự án CM theo 6 nhánh Phân loại, ký lần lượt theo thứ tự.', 'Signers come from the project list across 6 branches, in sequence.'),
     ('Chắc chắn', 'Certain'), ('6 nhánh ký, 4–5 người/nhánh, tự điền', '6 branches, 4–5 signers each, auto-filled'), ('Cầm phiếu giấy đi xin chữ ký từng phòng', 'Walking paper forms to each office')),
    ('a24_tab_lien_ket', ('Biết phiếu đã ký tới ai', 'Know who has signed'),
     ('Tab Liên kết và thẻ Pipeline hiện Đã ký x/y, người đang giữ lượt.', 'The Links tab and Pipeline cards show signed x/y and who is next.'),
     ('Chắc chắn', 'Certain'), ('100% lượt ký có người, giờ', '100% of signatures logged with who and when'), ('Gọi điện hỏi "phiếu đang ở phòng nào"', 'Calling around to find the form')),
    ('a01_pipeline', ('Rút ngắn thời gian trình ký', 'Shorter signing time'),
     ('Người sau nhận thông báo ngay khi người trước ký; không phải chờ chuyển giấy.', 'The next signer is notified the moment the previous one signs.'),
     ('Mục tiêu', 'Target'), ('Giảm ≥50% thời gian từ lập phiếu đến đủ chữ ký sau 1 tháng', '≥50% less time from request to fully signed within a month'), ('Trình ký giấy 2–3 ngày/phiếu (cần đo mốc gốc)', 'Paper signing 2–3 days/form (baseline to measure)')),
]

def benefits():
    o = ['<div class="ben">']
    for key, t, d, lab, num, before in BEN:
        cls = 'ok' if lab[0] == 'Chắc chắn' else 'tg'
        o.append(f'<div class="bc"><div class="bt"><h4>{LP(t)}</h4><p>{LP(d)}</p><p class="num"><span class="lab {cls}">{LP(lab)}</span>{LP(num)}</p>'
                 f'<p class="bef">{L("Trước:", "Before:")} <s>{LP(before)}</s></p><a href="{C.IMG_LINK[key]}" target="_blank" rel="noopener">{L("Xem trên Base ↗", "View on Base ↗")}</a></div>{fig(key)}</div>')
    o.append('</div>')
    o.append(f'''<div class="aiblk"><div class="aih"><span>✦ AI</span><h4>{L("AI Agent đọc Phiếu YCVT thay bạn", "The AI Agent reads the request for you")}</h4>
<p>{L("Ngay sau khi nộp, AI Agent “Đọc phiếu YCVT” đọc file đính kèm và điền Bảng vật tư; bạn chỉ soát và bấm Áp dụng. Ảnh bên dưới là kết quả thật trên phiếu mẫu.", "Right after you submit, the “Đọc phiếu YCVT” agent reads the attachment and fills the material table; you only check and press Áp dụng. Screens below are real.")}</p>
<div class="aik"><div><b>~1 {L("phút", "min")}</b><span>{L("AI đọc xong một phiếu", "for AI to read one form")}</span><em>{L("Chắc chắn", "Certain")}</em></div>
<div><b>-80%</b><span>{L("thời gian nhập bảng vật tư", "time typing the material table")}</span><em>{L("Mục tiêu", "Target")}</em></div>
<div><b>0</b><span>{L("phiếu AI tự chuyển — người bấm Áp dụng", "tickets moved by AI alone — people press Áp dụng")}</span><em>{L("Chắc chắn", "Certain")}</em></div></div></div>
<div class="aiimgs">{fig("a15_ai_bang_vat_tu")}{fig("a16_ai_ap_dung")}</div></div>''')
    return ''.join(o)

def statuses():
    st = [('Tạo phiếu', 'Created', '#94a3b8'), ('Đang chạy · AI đọc file · chờ ký', 'Running · AI reading · awaiting signatures', '#ffb300'), ('Hoàn thành · có file đã ký', 'Completed · signed file stored', '#16a34a')]
    a = '<span class="sa">→</span>'.join(f'<span class="st" style="--sc:{c}">{L(v, e)}</span>' for v, e, c in st)
    return (f'<div class="stl">{a}</div><div class="stl2"><span class="st" style="--sc:#ff3b5c">{L("Thất bại", "Failed")}</span><span class="st" style="--sc:#94a3b8">{L("Đã huỷ", "Cancelled")}</span><span class="st" style="--sc:#0068ff">{L("Đóng băng", "Frozen")}</span>'
            f'<span class="stn">{L("Trong lúc Đang chạy: Yêu cầu vật tư → AI Agent → Ký YCVT (Đã ký x/y). Người ký Từ chối → phiếu về lại Yêu cầu vật tư. Thất bại = yêu cầu ký hết hạn hoặc lỗi hệ thống. Huỷ / Đóng băng do chủ quy trình bấm ở ⋯.", "While Running: request → AI Agent → Ký YCVT (signed x/y). A decline sends it back to the request step. Failed = signing request expired or a system error. Cancel / Freeze via ⋯ by the process owner.")}</span></div>')

# ---------- AI ----------
def ai():
    q = ''.join(f'<tr><td><span class="chip" style="--rc:{ROLE[r]["color"]}">{LP(ROLE[r]["short"])}</span></td><td>{LP(t)}</td><td><button class="cpy" data-copy="{html.escape(t[0])}">{L("Chép", "Copy")}</button></td></tr>' for r, t in C.AI_QS)
    rules = [('AI Agent chỉ đọc file Phiếu yêu cầu VT và điền Bảng vật tư — không quyết định ai ký.', 'The AI Agent only reads the request file and fills the table — it never decides who signs.'),
             ('AI gợi ý, người quyết: Áp dụng, Gửi hồ sơ ký, Ký ngay đều do người bấm.', 'AI suggests, people decide: Áp dụng, sending and signing stay human.'),
             ('Luôn soát số lượng AI điền với file gốc trước khi Áp dụng.', 'Always check AI quantities against the source before applying.'),
             ('Dùng file Word/PDF có chữ; ảnh chụp, bản scan dễ đọc sai.', 'Use text Word/PDF; photos and scans are misread more often.'),
             ('Không dán số tài khoản, mật khẩu vào ô hỏi trợ lý ✦.', 'Never paste account numbers or passwords into the ✦ assistant.')]
    return (f'<div class="aimap"><div><h5>{L("AI Agent trong luồng", "AI Agent inside the flow")}</h5><p>{L("Bước tự động sau khi nộp: đọc Phiếu YCVT, điền Bảng vật tư, chờ người được giao bấm Áp dụng hoặc Thử lại.", "Runs after you submit: reads the request, fills the table, waits for the assignee to apply or retry.")}</p></div>'
            f'<div><h5>{L("Trợ lý AI ✦", "✦ Assistant")}</h5><p>{L("Trên mọi phiếu: tóm tắt bảng vật tư, chỉ người đang giữ lượt ký, nhắc phiếu chờ bạn.", "On any ticket: summarizes the table, shows who holds the signing turn, lists tickets waiting on you.")}</p></div></div>'
            f'<div class="g2">{fig("a14_ai_dang_chay")}{fig("a15_ai_bang_vat_tu")}</div>'
            f'<h4>{L("Câu hỏi mẫu theo vai trò", "Sample prompts by role")}</h4><div class="tblw"><table class="aiq">{q}</table></div>'
            f'<h4>{L("5 nguyên tắc", "5 rules")}</h4><ol class="rules">{"".join(f"<li>{LP(r)}</li>" for r in rules)}</ol>')

# ---------- Tình huống ----------
def issues():
    chips = f'<button class="if on" data-r="">{L("Tất cả", "All")}</button>' + ''.join(f'<button class="if" data-r="{r["id"]}" style="--rc:{r["color"]}">{LP(r["short"])}</button>' for r in C.ROLES)
    cards = []
    for i in C.ISSUES:
        rc = ''.join(f'<span class="chip" style="--rc:{ROLE[k]["color"]}">{LP(ROLE[k]["short"])}</span>' for k in i['roles'])
        idx = nodia(' '.join([i['q'][0], i['q'][1], i['cause'][0], i['fix'][0], i['kw'], i['tag'][0]]))
        cause = '' if i['cause'][0] == '—' else f'<p><b>{L("Nguyên nhân:", "Cause:")}</b> {LP(i["cause"])}</p>'
        qi = nodia(i['q'][0] + ' ' + i['q'][1] + ' ' + i['kw'])
        cards.append(f'''<details class="iss" id="{i["id"]}" data-roles="{" ".join(i["roles"])}" data-idx="{html.escape(idx)}" data-q="{html.escape(qi)}">
<summary><span class="itag">{LP(i["tag"])}</span><span class="iq">{LP(i["q"])}</span>{rc}</summary>
<div class="ib"><div>{cause}<p class="fix"><b>{L("Cách xử lý:", "Fix:")}</b> {LP(i["fix"])}</p>
<p class="ilk"><a href="#{i["step"]}">{L("Xem hướng dẫn", "See guide")} {i["step"]} →</a></p></div>{fig(i["img"])}</div></details>''')
    return (f'<div class="isbar"><input id="isq" type="search" placeholder="Gõ vấn đề, vd: thiếu người ký, AI điền sai, ký ngay báo lỗi…" data-ph-en="Type a problem, e.g. missing signer, AI table wrong, sign error…" autocomplete="off">'
            f'<div class="ifs">{chips}</div><span id="iscnt"></span></div><div id="isl">{"".join(cards)}</div>'
            f'<p id="isnone" hidden>{L("Không thấy tình huống phù hợp. Thử từ khác, hoặc liên hệ Quản trị app.", "No match. Try other words or contact the app admin.")}</p>')

def setup():
    o = []
    for s in C.SETUP:
        o.append(f'<div class="su" id="{s["id"]}"><div class="sut"><span class="sid">{s["id"]}</span><h4>{LP(s["title"])}</h4>{pins(L(s["body"][0], s["body"][1], "p"))}</div>{fig(s["img"])}</div>')
    o.append(f'<h4>{L("Checklist khi thêm/đổi quy trình", "Checklist when adding/changing a process")}</h4><ul class="chk">' + ''.join(f'<li>{LP(c)}</li>' for c in C.CHECKLIST) + '</ul>')
    return ''.join(o)

def toc():
    parts = [
        ('I', '#2563eb', ('Tổng quan', 'Overview'), [('s-flow', ('1 · Lưu đồ phiếu', '1 · Ticket flow')), ('s-status', ('2 · Trạng thái một phiếu', '2 · Ticket statuses')), ('s-ben', ('3 · Lợi ích', '3 · Benefits'))]),
        ('II', '#0e9f6e', ('Hướng dẫn chi tiết', 'Step-by-step'), [('s-matrix', ('4 · Hành trình × Vai trò', '4 · Journey × Roles'))] + [(s['id'], (f'{s["id"]} · ' + s['title'][0], f'{s["id"]} · ' + s['title'][1])) for s in C.STEPS] + [('s-ai', ('5 · Dùng AI', '5 · Using AI'))]),
        ('III', '#e5383b', ('Gặp vấn đề?', 'Troubleshooting'), [('s-iss', ('6 · Tra cứu tình huống', '6 · Find a fix'))]),
    ]
    o = []
    for n, c, t, items in parts:
        li = ''.join(f'<a href="#{a}">{LP(b)}</a>' for a, b in items)
        o.append(f'<details open class="tp" style="--pc:{c}"><summary><b>{n}</b> {LP(t)}</summary>{li}</details>')
    return ''.join(o)

def band(n, color, title, sub):
    return f'<div class="part"><span class="eyebrow">{L("PHẦN", "PART")} {n}</span><h2>{LP(title)}</h2><p>{LP(sub)}</p></div>'

def main():
    t = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    nimg = len([k for k in os.listdir(os.path.join(HERE, 'web'))])
    R = {
        '{{toc}}': toc(), '{{flow}}': flow(), '{{status}}': statuses(), '{{ben}}': benefits(), '{{matrix}}': matrix(),
        '{{rail}}': rail(), '{{jnav}}': jnav(), '{{steps}}': steps_html(), '{{ai}}': ai(), '{{issues}}': issues(),
        '{{band1}}': band('I', '#2563eb', ('Tổng quan', 'Overview'), ('Mục 1–3 · Phiếu chạy thế nào, ai làm gì', 'Sections 1–3 · How tickets flow, who does what')),
        '{{band2}}': band('II', '#0e9f6e', ('Hướng dẫn chi tiết', 'Step-by-step guide'), ('Mục 4–5 · 7 bước, ảnh thật có đánh số', 'Sections 4–5 · 7 steps, numbered real screenshots')),
        '{{band3}}': band('III', '#e5383b', ('Gặp vấn đề?', 'Troubleshooting'), ('Mục 6 · Gõ vấn đề, ra cách xử lý', 'Section 6 · Type a problem, get the fix')),
        '{{rolemap}}': json.dumps({'map': C.RMAP, 'steps': [s['id'] for s in C.STEPS], 'rdo': {k: {r: v[0] for r, v in d.items()} for k, d in C.RDO.items()}, 'rdoen': {k: {r: v[1] for r, v in d.items()} for k, d in C.RDO.items()}}, ensure_ascii=False),
        '{{imgs}}': json.dumps(_IMG).replace('</', '<\\/'),
        '{{nimg}}': str(len(_IMG)),
        '{{vcxlogo}}': 'data:image/png;base64,' + base64.b64encode(open(os.path.join(HERE, 'vcx_logo.png'), 'rb').read()).decode(), '{{niss}}': str(len(C.ISSUES)),
    }
    for k, v in R.items():
        t = t.replace(k, v)
    out = os.path.join(HERE, 'out')
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(t)
    print('size MB', round(len(t.encode()) / 1e6, 2))

if __name__ == '__main__':
    main()
