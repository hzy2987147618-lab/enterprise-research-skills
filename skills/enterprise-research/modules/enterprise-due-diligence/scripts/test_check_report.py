"""Small in-memory regression check. No user files are created or changed."""
from check_report import editorial_review, industry_review, peer_review, content_review, ledger_review, END, NS, ET, review


def sample(*parts, tail=True):
    body = ET.Element(NS + "body")
    p = ET.SubElement(body, NS + "p")
    for text, style in parts:
        run = ET.SubElement(p, NS + "r")
        props = ET.SubElement(run, NS + "rPr")
        if style in {"yellow", "bold"}:
            ET.SubElement(props, NS + "shd", {NS + "fill": "FFF2A8"})
        if style in {"bold", "label"}:
            ET.SubElement(props, NS + "b")
        ET.SubElement(run, NS + "t").text = text
    if tail:
        body.append(sample((END, "label"), ("核对厂区租约，确认使用面积。", ""), tail=False)[0])
    return body


def test_review():
    valid = sample(("A7 Pro", ""), ("约80", "yellow"), ("克", "yellow"),
                   ("（甲公司）", ""), ("（待补：", "yellow"), ("全厂使用面积）", "yellow"))
    assert not list(review(valid))
    assert len(list(review(valid, end_only=True))) == 1
    assert len(list(review(sample(("待补", "yellow"), tail=False)))) == 2
    assert list(review(sample(("（待补：面积）", "bold"))))
    assert list(review(sample(("（待补：资料）", "yellow"))))
    assert list(review(sample(("A7（供货方） Pro", ""))))
    assert list(review(sample(("B234", "yellow"))))
    value = sample(("145名", "yellow"), tail=False)
    assert list(review(value)) and not list(review(value, no_sources=True))
    assert list(review(sample(("（待补：", ""), ("厂区面积）", "yellow"))))
    assert not list(review(sample((END[:-1], "label"), ("。", "label"), ("核对合同。", ""), tail=False)))
    for parts in [((END, ""), ("核对合同。", "")),
                  ((END[:-1], "label"), ("。核对合同。", "")),
                  ((END + "核对合同。", "label"),)]:
        assert any("加粗" in issue for issue in review(sample(*parts, tail=False)))
    duplicate = sample(("（待补：客户回款）", "yellow"))
    duplicate.insert(1, sample(("（待补：客户 回款）", "yellow"), tail=False)[0])
    assert len(list(review(duplicate))) == 1
    assert any("重复" in msg for msg in review(duplicate))
    assert any("风险条件" in msg for msg in review(sample(("盈利取决于交付。", ""))))
    assert not list(review(sample(("若合同约定的验收期届满仍未交付，供应商须承担违约金。", ""))))
    valid.append(sample(("附加段落", ""), tail=False)[0])
    assert list(review(valid))


def test_business():
    def hints(t):
        return [m for m in content_review(sample((t, ""), tail=False)) if not m.startswith("结构")]
    for t in ("收盘价", "已完成13轮融资", "应如何证明竞争力", "研发成果核验分三步"):
        assert hints(t)
    assert not hints("若未按时验收，客户有权解除合同。")
    h = "编号 主体 业务 事项 事件日 公告日 数值 单位 原件 状态 后续 报告原句".split()
    r = "F1 甲 制造 增资 1月 2月 12 万元 公告 已证实 无 已增资".split()
    assert not list(ledger_review([h, r], "已增资"))
    fields = h + ["有效起止", "最后核实日", "时效状态", "对应章节"]
    history = r + ["2025年", "2025-12-31", "历史", "4"]
    assert not list(ledger_review([fields, history], "已增资"))
    for column, value, expected in [
        (-3, "2025-02-30", "最后核实日"), (-3, "9999-01-01", "晚于今天"),
        (-2, "现任", "时效状态"), (-4, "", "有效期间"), (-1, "", "对应章节"),
    ]:
        case = history.copy()
        case[column] = value
        assert expected in "".join(ledger_review([fields, case], "已增资"))
    for status in ("冲突", "待核", "已变更"):
        case = history.copy()
        case[-2], case[10] = status, ""
        assert "冲突处理" in "".join(ledger_review([fields, case], "已增资"))
    for amount, expected in [("12", "重复事件"), ("20", "口径冲突")]:
        other = r.copy()
        other[0], other[5], other[6] = "F2", "3月", amount
        assert expected in "".join(ledger_review([h, r, other], "已增资"))
    assert "原句未匹配" in "".join(ledger_review([h, r], "拟增资"))
    assert "未核" in "".join(ledger_review([h], ""))


def test_peers():
    def sample_table(title, field):
        root = ET.Element(NS + "body")
        table = ET.SubElement(root, NS + "tbl")
        for pair in [(title, field), ("甲公司", "有资料")]:
            tr = ET.SubElement(table, NS + "tr")
            for text in pair:
                ET.SubElement(ET.SubElement(tr, NS + "tc"), NS + "t").text = text
        return root
    old = sample_table("公司", "最新估值")
    assert not list(peer_review(old, [old], ["甲公司"]))
    assert "乙公司" in "".join(peer_review(old, [], ["乙公司"]))
    assert "缺少 甲公司" in "".join(peer_review(sample_table("采购选择", "交付"), [old], []))
    assert "估值" in "".join(peer_review(sample_table("公司", "产品"), [old], []))


def test_industry():
    doc = ET.Element(NS + "body")
    for text in ["五、行业概况", "（一）需求", "只有泛论", "（二）应用", "项目记录" * 60, "六、产业链", "（一）上游"]:
        p = ET.SubElement(doc, NS + "p")
        if "、" in text:
            ET.SubElement(ET.SubElement(p, NS + "pPr"), NS + "pStyle", {NS + "val": "h1"})
        ET.SubElement(p, NS + "t").text = text
    issues = list(industry_review(doc, {"h1"}))
    assert len(issues) == 1 and "需求" in issues[0]


def test_editorial():
    doc = sample(("（二）登记信息与名称沿革", ""), tail=False)
    def add(text):
        doc.append(sample((text, ""), tail=False)[0])
    add("报告主体是甲公司。东区设备项目的成交方是子公司。下文简称前者为母公司。")
    table = ET.SubElement(doc, NS + "tbl")
    table.append(sample(("采购订单", ""), tail=False)[0])
    add("（三）客户与合同")
    fact = "东区设备项目的成交供应商为子公司，采购设备用于采集操作数据和场景验证。"
    add(fact)
    add(fact.replace("东区", "西区"))
    add(fact)
    add("签约不能证明验收，也不能证明已经回款。")
    add("客户未验收时有权暂缓付款，具体金额未披露。")
    notes = list(editorial_review(doc, set()))
    for keyword, count in [("登记小节", 2), ("行文", 1), ("长句重复", 1), ("多次排除", 1)]:
        assert sum(keyword in s for s in notes) == count, notes
    assert not list(editorial_review(sample(("甲公司在完成登记后将住所迁至新区。", "")), set()))


if __name__ == "__main__":
    test_editorial()
    test_industry()
    test_peers()
    test_review()
    test_business()
    print("Word 复核用例通过")
