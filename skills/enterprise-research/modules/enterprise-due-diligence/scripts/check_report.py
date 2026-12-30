"""Read-only review of recurring editorial errors in enterprise DD Word files."""
import argparse
from datetime import date
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from compare_length import NS, source_end, value

END = "待查证与资料缺漏。"
GAP = re.compile(r"（待补：([^（）\n]+)）")
METHOD = re.compile(r"验证环节看什么|关注点能支持判断的资料|参与者常见购买或交付对象|"
                    r"应看材料|统一的比较条件|能支持事实的材料|核对的生产证据|看到什么才有判断力")
SPLIT = re.compile(r"[A-Za-z]+[\w.-]*\d（[^（）\n]{1,45}）\s*(?:Pro|Max|Plus|Ultra|Lite|Mini|SE)\b", re.I)
MODEL = re.compile(r"(?:[A-Za-z]{1,10}\s*[-]?\d+(?:[-.]\d+)*[A-Za-z]*)(?:\s+(?:Pro|Max|Plus|Ultra|Lite|Mini|SE))?", re.I)
YELLOW = "FFF2A8"
VAGUE = re.compile(r"取决于|有望形成优势|具有一定潜力|基础较好|建议持续关注|仍需进一步验证|能否.{1,24}直接关系到")


def text_of(node):
    return "".join(t.text or "" for t in node.iter(NS + "t"))


def check_paragraph(p, end_only=False, no_sources=False):
    text = text_of(p)
    matches = list(GAP.finditer(text))
    if text.count("待补") != len(matches):
        yield "缺项须用全角括注并写清字段"
    if matches and end_only:
        yield "本次只在末段说明缺项"
    if matches and text.strip().startswith(END):
        yield "末段直接写材料和用途"
    if SPLIT.search(text):
        yield "型号疑被来源括注拆开"
    if VAGUE.search(text) and not text.strip().startswith(END):
        yield "复核是否有具体结果或风险条件，保留有依据的限定"
    spans = []
    label_start = len(text) - len(text.lstrip())
    label_end = label_start + len(END) if text.lstrip().startswith(END) else 0
    label_ok = True
    highlighted = []
    pos = 0
    for run in p.iter(NS + "r"):
        part = text_of(run)
        if not part:
            continue
        props = run.find(NS + "rPr")
        shade = run.find(f"{NS}rPr/{NS}shd")
        yellow = shade is not None and shade.get(NS + "fill", "").upper() == YELLOW
        regular = props is None or all(
            props.find(NS + tag) is None or value(props, NS + tag) in {"false", "0", "off"}
            for tag in ("b", "bCs"))
        black = value(run, f"{NS}rPr/{NS}color").lower() in {"", "auto", "000000"}
        spans.append((pos, pos + len(part), yellow and regular and black))
        if label_end:
            bold = run.find(f"{NS}rPr/{NS}b") is not None and value(run, f"{NS}rPr/{NS}b") not in {"0", "off", "false"}
            if pos < label_end and pos + len(part) > label_start and not bold:
                label_ok = False
            if pos + len(part) > label_end and part[max(0, label_end - pos):].strip() and not regular:
                label_ok = False
        pos += len(part)
        if yellow:
            if highlighted and highlighted[-1][1] == spans[-1][0]:
                highlighted[-1][1] = pos
            else:
                highlighted.append([spans[-1][0], pos])
    if not label_ok:
        yield "末段仅将“待查证与资料缺漏。”含句号加粗，后文用常规字重"
    for start, stop in highlighted:
        part = text[start:stop].strip()
        if any(m.start() < stop and m.end() > start for m in matches) or "待补" in part:
            continue
        if MODEL.fullmatch(part):
            yield "疑似型号被标黄，请核对 " + part
        elif not no_sources and re.search(r"\d", part):
            end = source_end(text, stop)
            if end == stop or text[stop:end].strip().startswith("（待补"):
                yield "标黄数据后缺具名来源，请核对 " + part
    for match in matches:
        if match[1].strip(" 、，。：…") in {"", "待补", "资料", "相关资料", "信息", "具体字段", "数据", "其他"}:
            yield "缺项未具体到字段"
        if any(not ok for start, end, ok in spans if start < match.end() and end > match.start()):
            yield "检查整条括注的浅黄底纹、常规字重和黑字"


def review(body, end_only=False, no_sources=False):
    paragraphs = [(p, text_of(p).strip()) for p in body.iter(NS + "p")]
    paragraphs = [(p, t) for p, t in paragraphs if t]
    if not paragraphs:
        yield "无法读取正文"
        return
    labels = sum(t.count(END) for _, t in paragraphs)
    if labels or any("待补" in t for _, t in paragraphs):
        if labels != 1 or not paragraphs[-1][1].startswith(END) or paragraphs[-1][1] == END:
            yield "核对缺漏汇总是否仅出现一次，且在最后一段写出材料与用途"
    seen = {}
    for i, (p, t) in enumerate(paragraphs, 1):
        for match in GAP.finditer(t):
            field = "".join(match[1].split())
            if field in seen:
                first = seen[field]
                yield f"段{i}（含表格） 缺项与段{first}重复，核对主体与期间  {field}"
            else:
                seen[field] = i
        for issue in check_paragraph(p, end_only, no_sources):
            yield f"段{i}（含表格） {issue}  {t[:42]}"
    for i, table in enumerate(body.iter(NS + "tbl"), 1):
        row = table.find(NS + "tr")
        heading = "".join(text_of(row).split()) if row is not None else ""
        if METHOD.search(heading):
            yield f"表{i} 复核是否为通用方法表  {heading[:50]}"



METHOD_TEXT = re.compile(r"应如何证明|核验分[一二三四五六七八九十\d]+步|应按.{0,30}回看|"
                         r"评价.{0,16}需要?区分|若把.{0,35}就会|应分别理解|不同层面|"
                         r"应重点关注|还需进一步|决定了?.{0,12}毛利")
CHAPTER = re.compile(r"^[一二三四五六七八九十]+、")


def industry_review(body, heading_ids):
    """Flag short sections for reading, not a minimum length."""
    active, label, length = False, "", 0
    for node in body:
        text = text_of(node).strip()
        heading = node.tag == NS + "p" and (value(node, f"{NS}pPr/{NS}pStyle") in heading_ids
                                           or value(node, f"{NS}pPr/{NS}outlineLvl") == "0")
        if heading or (active and node.tag == NS + "p" and re.match(r"^（[一二三四五六七八九十]+）", text)):
            if label and length < 200:
                yield f"未核：第五章{label}较短，复核行业实证、对照条件与经营结论，勿按字数填充"
            if heading:
                active = text.startswith("五、")
            label, length = (text if active and not heading else ""), 0
        elif active:
            length += len(re.sub(r"\s", "", text))


def whitespace_review(path):
    import fitz
    with fitz.open(path) as pdf:
        if len(pdf) < 5:
            raise ValueError("PDF 页数不足，检查是否为完整的17章报告")
        for i in range(3, len(pdf) - 1):
            page = pdf[i]
            h = page.rect.height
            boxes = [b[:4] for b in page.get_text("blocks") if b[4].strip()]
            boxes.extend(image["bbox"] for image in page.get_image_info())
            bottom = max((y1 for _, y0, _, y1 in boxes if y0 < .92*h and y1 > .08*h), default=.08*h)
            blank = (.92*h - bottom) / (.84*h)
            if blank >= .25:
                yield f"结构：PDF 第{i+1}页正文区尾部约{blank:.0%}空白，复核强制分页、图表和段落同页设置"


def editorial_review(body, heading_ids):
    """Flag passages for a human editor. Keep qualifications and distinct events."""
    seen = {}
    registration = False
    for i, node in enumerate(body, 1):
        if node.tag not in (NS + "p", NS + "tbl"):
            continue
        t = text_of(node).strip()
        if not t:
            continue
        table = node.tag == NS + "tbl"
        if not table:
            style = value(node, f"{NS}pPr/{NS}pStyle")
            if style in heading_ids or value(node, f"{NS}pPr/{NS}outlineLvl") == "0" or CHAPTER.match(t):
                registration = False
                continue
            if re.match(r"^（[一二三四五六七八九十]+）", t):
                registration = bool(re.search(r"登记信息|工商登记|名称沿革|曾用名", t))
                continue
        if registration and re.search(r"成交方|采购订单|成交供应商|项目成交|中标金额|负责集团层面的股权融资", t):
            yield f"正文块{i} 登记小节夹带项目或融资，复核所属章节和紧邻表格  {t[:44]}"
        if t.startswith(END):
            continue
        if re.search(r"报告主体是|下文简称前者|本次回查|两者容易混淆|按不同名称保留|便于按名称检索", t):
            yield f"正文块{i} 行文或核查说明，改为直接陈述  {t[:44]}"
        if not table and len(re.findall(r"不能据此|无法据此|不代表|不能证明|不能直接|也不能|不能将", t)) >= 2:
            yield f"正文块{i} 多次排除假设，保留实际阶段及影响判断的限制  {t[:44]}"
        paragraphs = node.iter(NS + "p") if table else [node]
        for p in paragraphs:
            for sentence in re.split(r"[。！？\n]", text_of(p)):
                key = "".join(sentence.split())
                if len(key) < 24 or key.startswith(("注：", "图注")):
                    continue
                prior = seen.setdefault(key, i)
                if prior != i:
                    yield f"正文块{i} 与正文块{prior}长句重复，核查有无新增信息  {key[:48]}"


def content_review(body, heading_ids=()):
    yield from editorial_review(body, heading_ids)
    yield from industry_review(body, heading_ids)
    titles = []
    for i, p in enumerate(body.iter(NS + "p"), 1):
        t = text_of(p).strip()
        if not t:
            continue
        if value(p, f"{NS}pPr/{NS}pStyle") in heading_ids or value(p, f"{NS}pPr/{NS}outlineLvl") == "0":
            titles.append(t)
        if METHOD_TEXT.search(t):
            yield f"段{i} 核实是否只讲方法、缺少企业结果。风险条件可保留  {t[:56]}"
        if re.search(r"收盘价|当日收盘", t):
            yield f"段{i} 核对交易日、交易所收市时刻及报告截点  {t[:56]}"
        if re.search(r"\d+\s*轮融资|融资\s*\d+\s*轮", t):
            yield f"段{i} 对照融资事件与报道日期去重  {t[:56]}"
    if len(titles) != 17 or len(set(titles)) != 17 or not all(CHAPTER.match(t) for t in titles):
        yield f"结构：识别出{len(titles)}个一级标题，核对17章及标题样式"
    else:
        guide = Path(__file__).resolve().parents[1] / "references/report-writing.md"
        chapter_table = guide.read_text(encoding="utf-8").split("## 统一的 17 章正文", 1)[-1]
        expected = [row.split("|")[1].strip() for row in chapter_table.splitlines()
                    if row.startswith("| ") and CHAPTER.match(row[2:])]
        if len(expected) != 17:
            yield "未核：请核对写作指南中的一级章名表"
        else:
            for number, (found, wanted) in enumerate(zip(titles, expected), 1):
                if "".join(found.split()) != "".join(wanted.split()):
                    yield f"结构：第{number}章应为 {wanted}，实际为 {found}"
    for i, table in enumerate(body.iter(NS + "tbl"), 1):
        cells = [text_of(c).strip() for r in table.findall(NS + "tr")[1:] for c in r.findall(NS + "tc")]
        if sum(t.startswith(("待补", "（待补")) for t in cells) >= max(3, len(cells) / 2):
            yield f"表{i} 多项未填，考虑合并缺口并写明已知经营事实"


def ledger_review(rows, report):
    required = {"编号", "主体", "业务", "事项", "事件日", "公告日", "数值", "单位", "原件", "状态", "后续", "报告原句"}
    rows = iter(rows)
    header = list(next(rows, ()))
    if len(header) != len(set(header)):
        yield "未核：存在重名列，请合并同名字段后重查"
        return
    if not required.issubset(header):
        yield "未核：事实表缺列 " + "、".join(sorted(required.difference(header)))
        return
    ids, events = set(), {}
    clean = lambda s: "".join(s.split())
    report = clean(report)
    for n, values in enumerate(rows, 2):
        r = {k: "" if v is None else str(v).strip() for k, v in zip(header, values)}
        if not any(r.values()):
            continue
        ident = r.get("编号", "")
        if not ident or ident in ids:
            yield f"事实行{n} 缺编号或编号重复"
        ids.add(ident)
        tag = f"事实行{n} {ident}"
        if "时效状态" in header and r.get("状态") != "不适用":
            timing = r.get("时效状态")
            if timing not in {"当期确认", "历史", "已变更", "冲突", "待核"}:
                yield f"未核：{tag} 补时效状态"
            if timing in {"冲突", "待核", "已变更"} and not r.get("后续"):
                yield f"未核：{tag} 补变化或冲突处理"
            if not r.get("有效起止") or not r.get("对应章节"):
                yield f"未核：{tag} 补有效期间和对应章节"
            try:
                verified = date.fromisoformat(r.get("最后核实日", ""))
                if verified > date.today():
                    yield f"未核：{tag} 最后核实日晚于今天"
            except ValueError:
                yield f"未核：{tag} 最后核实日应为 YYYY-MM-DD"
        if r.get("状态") in {"冲突", "未查"}:
            yield f"未核：{tag} {r['状态']}，请回查原件与后续进展"
        elif r.get("状态") not in {"已证实", "单方披露", "已查缺证", "不适用"}:
            yield f"未核：{tag} 状态待核对"
        if not all(r.get(k) for k in ("主体", "业务", "事项", "原件")):
            yield f"未核：{tag} 补主体、业务、事项及原件或查询记录"
        if r.get("数值") and not r.get("单位"):
            yield f"{tag} 数值缺单位"
        key = tuple(r.get(k, "") for k in ("主体", "业务", "事项", "事件日"))
        amount = (r.get("数值"), r.get("单位"))
        if all(key):
            if key in events:
                prior, old = events[key]
                flag = "口径冲突" if old != amount else "疑似重复事件"
                yield f"{tag} 与{prior}{flag}，核对交割及统计范围"
            events[key] = (ident, amount)
        quote = clean(r.get("报告原句", ""))
        if quote and quote not in report:
            yield f"{tag} 原句未匹配，回核成稿与底稿"
        if not quote and r.get("状态") in {"已证实", "单方披露"}:
            yield f"未核：{tag} 未关联报告原句，核对是否漏写"
    if not ids:
        yield "未核：事实表没有记录"


def read_ledger(path, report):
    if path.suffix.lower() == ".csv":
        import csv
        with path.open(encoding="utf-8-sig", newline="") as stream:
            yield from ledger_review(csv.reader(stream), report)
    else:
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            yield from ledger_review(book["事实"].values, report)
        finally:
            book.close()

def peer_rows(body):
    for table in body.iter(NS + "tbl"):
        rows = [[text_of(c).strip() for c in r.findall(NS + "tc")] for r in table.findall(NS + "tr")]
        if not rows or not rows[0] or rows[0][0] not in {"公司", "企业", "同行", "企业名称", "公司名称"}:
            continue
        header = "".join(rows[0][1:])
        if re.search("估值|市值|型号|产品|技术路线|量产|交付|营收|竞争", header):
            for row in rows[1:]:
                if len(row) > 1 and row[0] and any(row[1:]):
                    yield row[0], bool(re.search("估值|市值", header))


def peer_review(body, baselines, peers):
    old = {pair for baseline in baselines for pair in peer_rows(baseline)}
    current = set(peer_rows(body))
    for name in sorted(set(peers) | {n for n, _ in old}):
        if not any(n == name for n, _ in current):
            yield f"未核：具名同行表缺少 {name}，核对原稿、简称及表头"
        elif (name, True) in old and (name, True) not in current:
            yield f"未核：{name} 缺少原有估值或市值比较列"


def main():
    parser = argparse.ArgumentParser(description="只读复核 Word 标记、末段及常见方法表。0 无提示，1 需复核，2 读取失败。")
    parser.add_argument("docx", type=Path)
    parser.add_argument("--end-only", action="store_true", help="仅在末段写缺项")
    parser.add_argument("--no-sources", action="store_true", help="无来源版跳过数据括注检查")
    parser.add_argument("--ledger", type=Path, help="事实表 XLSX 或 UTF-8 CSV")
    parser.add_argument("--baseline", action="append", type=Path, default=[], help="同公司原稿，可多次使用")
    parser.add_argument("--peer", action="append", default=[], help="须进入企业对照表的名称，可重复")
    parser.add_argument("--pdf", type=Path, help="同版 Word 导出的 PDF，复核正文页尾空白，需 PyMuPDF")
    args = parser.parse_args()
    try:
        with ZipFile(args.docx) as doc:
            body = ET.fromstring(doc.read("word/document.xml")).find(NS + "body")
            styles = ET.fromstring(doc.read("word/styles.xml"))
            heading_ids = {s.get(NS + "styleId") for s in styles.findall(NS + "style")
                           if value(s, NS + "name").lower().replace(" ", "") in {"heading1", "标题1"}}
        if body is None:
            raise ValueError("缺少 Word 正文")
        issues = list(review(body, args.end_only, args.no_sources))
        checks = list(content_review(body, heading_ids))
        originals = []
        for path in args.baseline:
            with ZipFile(path) as old:
                original = ET.fromstring(old.read("word/document.xml")).find(NS + "body")
                if original is None:
                    raise ValueError(f"{path} 缺少 Word 正文")
                originals.append(original)
        if originals or args.peer:
            checks.extend(peer_review(body, originals, args.peer))
        if args.pdf:
            checks.extend(whitespace_review(args.pdf))
        if args.ledger:
            checks.extend(read_ledger(args.ledger, text_of(body)))
    except (OSError, BadZipFile, KeyError, ET.ParseError, ValueError, ImportError) as exc:
        print("读取失败", exc)
        return 2
    for issue in issues:
        print("【格式与原有规则】", issue)
    for item in checks:
        print(item if item.startswith(("结构：", "未核：")) else "【内容疑点】" + item)
    if not args.ledger:
        print("未核：未绑定事实表，未执行原句和事件对照。")
    issues.extend(checks)
    print(f"{args.docx.name} 共 {len(issues)} 条复核提示。提示数量不代表业务通过。另查原件、业务与判断关联、图片、继承样式及实排。")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
