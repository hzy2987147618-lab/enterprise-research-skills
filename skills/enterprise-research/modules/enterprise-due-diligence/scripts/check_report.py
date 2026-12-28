"""Read-only review of recurring editorial errors in enterprise DD Word files."""
import argparse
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

def content_review(body, heading_ids=()):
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

def main():
    parser = argparse.ArgumentParser(description="只读复核 Word 标记、末段及常见方法表。0 无提示，1 需复核，2 读取失败。")
    parser.add_argument("docx", type=Path)
    parser.add_argument("--end-only", action="store_true", help="仅在末段写缺项")
    parser.add_argument("--no-sources", action="store_true", help="无来源版跳过数据括注检查")
    parser.add_argument("--ledger", type=Path, help="事实表 XLSX 或 UTF-8 CSV")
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
