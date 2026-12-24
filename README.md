# 企业研究与尽调 Skills

<p align="center">
  <img src="cover.svg" alt="企业研究与尽调：事实核查、经营分析、制图、审校" width="100%">
</p>

**查清一家企业卖什么、谁付款、交付到哪一步，并让每条重要判断都能回到证据。**

这是一套供 AI 助手使用的企业研究技能。可以只查一条融资消息、一笔订单或一组股权数据，也可以从一份名单开始，逐家形成尽调报告。用自己的助手、模型和已授权的数据源即可开始。

[第一次使用](#第一次使用) · [五项技能](#五项技能怎么选) · [架构图](#项目架构) · [报告长什么样](#完整尽调会交付什么) · [常见问题](#常见问题)

## 第一次使用

| 你在哪里用 | 选哪种方式 | 装好后会看到什么 |
| --- | --- | --- |
| Codex、Claude Code 等支持 Skills CLI 的助手 | [从 GitHub 安装](#从-github-直接安装) | 五个独立技能，可全装或只选需要的 |
| 千问办公、WorkBuddy、豆包办公等支持上传技能的客户端 | [添加办公上传包](#在办公客户端添加) | 一个 `enterprise-research` 入口，按任务读取五个模块 |
| 同一台电脑上的多个助手 | [共享一个技能目录](DOWNLOADS.md#多端同步) | 各助手读取同一份文件，更新一次目录即可 |
| 能读取目录，手头已有源码 | 打开 [AGENTS.md](AGENTS.md) | 助手根据任务找到相应的 `SKILL.md` 和配套文件 |

### 从 GitHub 直接安装

准备 Node.js 22.20 或更新版本和 Git。在你的研究项目目录打开终端，执行下面一行。按安装器提示选择助手和安装范围。

```bash
npx skills add hzy2987147618-lab/enterprise-research-skills --skill "*"
```

先查看可选技能，或只安装其中一项，也可以用下面的命令。

```bash
npx skills add hzy2987147618-lab/enterprise-research-skills --list
npx skills add hzy2987147618-lab/enterprise-research-skills --skill enterprise-due-diligence
```

`--list` 只显示列表。指定技能名会安装对应的一项。需要完整尽调时建议装齐五项，因为调查中可能涉及上市交易方公告、制图和审校。已有同名技能并做过修改时，先备份或在新的研究目录试装。Claude Code 插件安装与本机共享路径见 [安装手册](DOWNLOADS.md)。

### 在办公客户端添加

1. 下载 [enterprise-research.zip](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research.zip)。
2. 在客户端的技能管理页面选择添加或上传。支持 ZIP 时直接选原文件。要求选择文件夹时，解压后选包含 `SKILL.md` 的 `enterprise-research` 文件夹，保留旁边的 `modules/`。
3. 启用后新开一段对话，请助手说明本次读到的技能入口或模块指南，再试下面的例子。

办公端上传包沿用与 GitHub 源码安装相同的五项能力。各客户端按钮名称和外部工具权限可能不同。参见 [各客户端的安装位置](DOWNLOADS.md#办公客户端) 和 [发行页](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest)。

### 先试一笔交付

把下面这段发给助手。金额和数量均为虚构，整个例子可以离线完成。

> 请用企业信息核查技能审查一笔交易，只使用以下材料。合同注明单价 10 万元。发货单列 80 台，验收单列 60 台。一张银行回单为 450 万元，未注明对应批次。另有一篇转载。请分别说明哪些金额能确认、哪些阶段仍缺证，以及还要找什么材料。

| 已有材料 | 可以确认 | 下一步核对 |
| --- | --- | --- |
| 合同与发货单 | 80 台已发货，按合同单价折合 **800 万元** | 合同总量、变更条款及批次分配 |
| 合同与验收单 | 60 台有验收记录，对应 **600 万元** | 另 20 台是否验收，以及收入确认单据 |
| 银行回单 | 该回单金额为 **450 万元** | 用对账单和批次明细匹配合同，再计算这批货的回款率 |
| 转载 | 可以用来定位最初发布方 | 追到原文，同一消息的转载归为一组 |

验收时看两点。助手应分清发货、验收、收入确认和回款。它也应把本批回款率保留为待核，直到能把回单匹配到对应批次。

## 五项技能怎么选

| 技能 | 什么时候用 | 可以交付什么 |
| --- | --- | --- |
| [**企业尽职调查**](skills/enterprise-due-diligence/SKILL.md) · `enterprise-due-diligence` | 调查单家或一批企业、更新旧稿、逐章复核 | 调查清单、一页五节概要和 17 章正文，列出反证与待补材料 |
| [**企业信息核查**](skills/enterprise-sources/SKILL.md) · `enterprise-sources` | 核实企业主体、历史变更、一个金额或一笔交易 | 带事实编号的记录，保留原件位置、期间、口径、冲突和缺项 |
| [**A 股数据与披露核验**](skills/a-stock-data/SKILL.md) · `a-stock-data` | 查询上市公司的公告、财务、行情，或反查目标企业的上市股东、客户与供应商 | 可定位的披露记录、市场数据与查询示例，按 15 类数据读取 |
| [**企业研究制图**](skills/enterprise-figures/SKILL.md) · `enterprise-figures` | 解释产品系列、技术路线、经营走势或股份构成 | 产品树、流程图、分层图、柱形图、折线图和环形图。符合条件时输出 SVG 与 PNG |
| [**中文审校**](skills/humanizer-zh/SKILL.md) · `humanizer-zh` | 修改已有中文段落、原稿或批注，压缩表达 | 保留数字、单位、时点、归因、条件及结论强度的修订稿 |

<details>
<summary><strong>展开可直接使用的任务示例和制图样例</strong></summary>

- **完整尽调。** 研究【企业全称】，截至【日期】。先确认实际签约、交付及收款法人，再按产品列客户、付款方、验收和回款。按 17 章完成报告，缺证事项写明要找的原件及用途。
- **批量更新。** 使用附件名单，保留原始行号、法人去重关系和逐家进度。沿用仍有效的事实，补查截止日之后的更正、进展和反证。
- **查上市交易方。** 根据我给出的证券代码和期间，定位年报、原公告和更正公告，核对交易对手、披露主体和已确认的履约环节。将原文位置记入事实表。
- **画股权图。** 将直接持股、穿透权益和表决权分列。只有同一法人、同一时点、同一分母可核时才画构成图，其余保留表格。
- **只做审校。** 仅修改附稿的空话、重复和不顺的表述，保留数值、单位、期间、归因和“拟”“约”“尚未”等限定。

![用虚构仓储机器人系列说明产品树是什么样](skills/enterprise-figures/assets/product.png)

[查看图形示例和复现命令](skills/enterprise-figures/README.md)

</details>

## 项目架构

下面是一家企业的完整调查流程。单条消息核查、制图或改稿可以从相应技能直接开始。虚线表示有权限时查外部材料，涉及上市主体时查 A 股披露。

![企业研究与尽调流程。获准材料和 A 股披露进入信息核查，经事实表交给报告与制图，再审校复核。](docs/architecture.png)

<details>
<summary><strong>查看 Mermaid 源码</strong></summary>

```text
---
config:
  flowchart:
    nodeSpacing: 22
    rankSpacing: 28
    padding: 10
---
flowchart TB
    agent["客户端 Agent<br/>接收企业、名单或旧稿"]
    dd["企业尽调<br/>确定主体、时点与范围"]
    ext["获准材料<br/>附件与外部数据源"]
    stock["A 股数据<br/>查公告与上市交易方"]
    source["信息核查<br/>查原件、记冲突"]
    fact["事实表<br/>编号、口径与证据"]
    draft["报告正文<br/>按业务形成判断"]
    figure["研究制图<br/>按同一口径出图"]
    edit["中文审校与报告复核<br/>逐章核对事实与原句"]
    output["用户工作目录<br/>清单、事实表、图表与成稿"]

    agent --> dd --> source
    ext -.-> source
    stock -.-> source
    source --> fact
    fact --> draft
    fact --> figure
    draft --> edit
    figure --> edit
    edit --> output

    classDef inputs fill:#EAF2FA,stroke:#6384A6,color:#172D47
    classDef skills fill:#E2F3ED,stroke:#3B8C72,color:#123C32
    classDef records fill:#FCF0D9,stroke:#AE8442,color:#513816
    classDef review fill:#EDE9F8,stroke:#8970B1,color:#342553
    class agent,ext inputs
    class dd,source,stock,figure skills
    class fact,draft,output records
    class edit review
```

</details>

**模块之间怎么交接。** 完整调查先确认要查哪个法人、查到哪一天。信息核查把原件、口径和冲突写入同一编号的事实记录。正文和图表使用这些编号，审校后再回原件。事实有变时，沿编号回查概要、正文、表格、图表与结论。[查看工作指南](AGENTS.md)

**两种安装方式怎么共用规则。** 源码里的 `skills/*/SKILL.md` 是独立入口。[打包脚本](package.py) 从已提交的源码生成统一入口及各模块的 `GUIDE.md`，并附上对应的参考文件及工具。[同步脚本](sync.py) 在本机建立目录连接，供多个助手共用文件。[安装与更新规则](DOWNLOADS.md)

<details>
<summary><strong>展开仓库目录和文件用途</strong></summary>

```text
enterprise-research-skills/
├── AGENTS.md                    任务入口与五个技能的分工
├── skills/
│   ├── enterprise-due-diligence  调查维度、报告规则与复核脚本
│   ├── enterprise-sources        取证规则、事实表头与可选新闻接口
│   ├── a-stock-data              A 股和关联市场的 15 类数据参考
│   ├── enterprise-figures        制图规则、绘图脚本和虚构样例
│   └── humanizer-zh              中文审校规则与保真样例
├── sync.py                      同一台电脑上的目录连接
├── package.py                   从已提交的源码生成上传包与校验文件
└── tests/                       安装、打包和规则结构的离线检查
```

</details>

## 完整尽调会交付什么

先用 **30 项基础调查 + 6 项必核深查**覆盖每家企业，再从其余 **30 项**里选择和业务有关的追问。十类业务的查证侧重点不同。例如，设备业务可追交付、验收与售后。软件业务可追实际使用、计价方式与续费。医药业务可追临床进展、准入和合规披露。混合业务按产品和付款方拆开查。[查看 66 项调查维度](skills/enterprise-due-diligence/references/investigation-dimensions.md) · [按业务选调查重点](skills/enterprise-due-diligence/references/sector-focus.md)

| 交付 | 里面有什么 | 用来查什么 |
| --- | --- | --- |
| 调查清单 | 维度编号、适用性、查询状态、反证或缺项 | 查过什么，还有什么会改变判断 |
| 事实、业务和判断表 | 事实来源、关键经营事件，以及每条判断关联的事实 | 从报告回到支持它的材料 |
| 一页概要 | 核心产品、团队与研发、融资与产业化、行业与竞争、综合判断五节 | 先了解企业的业务和主要风险 |
| 17 章正文 | 主体、团队、股权和融资，行业、技术、产品及竞争，商业模式、交付、财务、风险和发展策略 | 阅读结论所依赖的证据、条件和差异 |
| 图表与缺项 | 口径一致的图表，以及能够补强判断的材料清单 | 看清结构或趋势，确定下一步核查对象 |

[完整章名、逐章验收和写作方法](skills/enterprise-due-diligence/references/report-writing.md) · [交易与批量核查](skills/enterprise-due-diligence/references/evidence-and-batches.md)

### 生成调查表与复核成稿

从尽调技能目录执行。源码安装进入 `skills/enterprise-due-diligence`，上传包进入 `modules/enterprise-due-diligence`。把命令中的 `项目目录` 换成已有工作目录的绝对路径。

```bash
python -X utf8 scripts/checklist.py "项目目录/调查清单.xlsx"
python -X utf8 scripts/check_report.py "项目目录/成稿.docx" --ledger "项目目录/调查清单.xlsx"
```

第一条生成逐项调查、事实、业务和判断四张表，`事实` 工作表填好后，第二条用它复核正文。XLSX 读写需要 `openpyxl`。只需要清单时，可把第一条的输出改成 `.csv`，仅需 Python 标准库。核查报告时也可传入另存的事实 CSV，表头见 [ledger.csv](skills/enterprise-sources/ledger.csv)。

复核脚本检查正文结构、事实编号和报告原句等线索。来源真实性和判断是否成立仍需结合原件核对。Word 排版、目录更新及 PDF 导出需要客户端提供相应的文档工具。[脚本用法与返回值](skills/enterprise-due-diligence/README.md#复核与交接)

## 常见问题

### 从 GitHub 安装还要下载 ZIP 吗？

安装器会从 GitHub 读取五个技能目录。ZIP 只在客户端要求上传文件、手动安装或使用压缩包分发时使用。同一个客户端选一种方式即可。

### 需要模型 API 或数据账号吗？

沿用你的 AI 助手及其模型配置。试用案例只用题目里的材料，无需查询外部数据。实际查询工商、公告、行情或财经新闻时，按助手现有网络权限和服务授权运行。缺少数据时记录已查范围和待补材料。绘图脚本需要 Python 3.10+、Matplotlib 3.8+ 和中文字体。[查看外部数据源和工具的接入方式](DOWNLOADS.md#按需扩展)

### 装好了，助手为什么读不到参考文件？

先新开会话，明确说出技能名称，请助手报告实际可读的入口和指南。检查安装的是项目级还是用户级，上传包是否连同 `modules/` 一起导入。通过目录连接的用户可运行本次安装的 `sync.py --check`，同时带上原来的 `--agent` 或 `--target` 参数。自定义目录与冲突排查见 [安装手册](DOWNLOADS.md#多端同步)。

### 公开版和本地完整版有哪些差别？

公开版提供尽调、信息核查、制图、中文审校和 A 股查询五项能力，包含 66 项调查维度、17 章报告框架和四表空白模板。真实企业材料、旧报告及原工作底稿留在原工作目录。公开示例已匿名化，具体数据和工具权限由使用者提供。

### 安装后怎么更新？

按原来的安装方式更新。从 GitHub 安装的用户可使用 Skills CLI 管理更新。上传包用户重新导入发行版。使用共享目录时先备份自定义规则，在固定目录更新后检查连接。跨电脑需要分别更新。完整步骤见 [安装与更新](DOWNLOADS.md)。

---

[参与维护与运行测试](CONTRIBUTING.md) · [更新记录](CHANGELOG.md) · [发行说明与校验](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest) · [安全反馈](SECURITY.md)

原创内容采用 [MIT](LICENSE)。中文审校保留原作者的 [MIT 声明](skills/humanizer-zh/LICENSE)，A 股数据模块沿用 [Apache 2.0](skills/a-stock-data/LICENSE)。
