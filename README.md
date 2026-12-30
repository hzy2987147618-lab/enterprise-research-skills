# 企业研究与尽调

<p align="center">
  <img src="cover.svg" alt="企业研究与尽调：事实核查、经营分析、制图、审校" width="100%">
</p>

**安装一次，直接说你想查什么。** 从一条融资消息到一批企业的尽调报告，都用 `enterprise-research`。提供企业全称、名单或已有材料即可开始。

> 帮我尽调【企业全称】。重点查它把什么产品卖给了谁，哪些订单已经验收，哪些款项已经收到。缺少凭据的地方，写清楚还要核对什么。

[安装](#第一次使用) · [提问示例](#你可以直接这样问) · [数据源](#能查到哪些数据) · [完整交付](#完整尽调会交付什么) · [常见问题](#常见问题)

## 第一次使用

同一个客户端选一种安装方式即可。**已装过旧版独立技能的用户，请先看[升级说明](DOWNLOADS.md#从旧版升级)。**

### 从 GitHub 直接安装

适用于支持 Skills CLI 的助手。准备 Node.js 22.20 或更新版本和 Git，在研究项目目录打开终端，按提示选择助手和安装范围。

```bash
npx skills add hzy2987147618-lab/enterprise-research-skills --skill enterprise-research
```

只想查看可安装项时，把 `--skill enterprise-research` 换成 `--list`。本仓库只列出 `enterprise-research`。[Claude Code 插件和多端共享](DOWNLOADS.md)

### 在办公客户端添加

下载 [enterprise-research.zip](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research.zip)，在支持上传技能的客户端添加。如果要求选择文件夹，解压后选择直接包含 `SKILL.md` 和 `modules/` 的 `enterprise-research` 目录。保留整个目录。

启用后新开会话，试试下面的问题。如果助手没有匹配到技能，明确指定 `enterprise-research`。只想读源码时，从[统一入口](skills/enterprise-research/SKILL.md)开始。

## 你可以直接这样问

| 想做什么 | 示例 |
| --- | --- |
| 完整尽调 | 研究【企业全称】，截至【日期】。按产品核实客户、付款方、验收和回款，给我完整报告。 |
| 批量调查 | 对附件里的企业逐家尽调。同一家法人合并调查，保留原始行号和每家的进度。 |
| 核实融资 | 【企业】最近一轮融资是什么时候？分开列公告日、工商变更日和有凭据的到账日。 |
| 查 A 股公告 | 查【证券代码】近三年的年报和更正公告，核实它与【企业】披露过哪些交易。 |
| 研究制图 | 用附件画直接持股构成图，把穿透权益和表决权另列。分母不清楚时保留表格。 |
| 修订报告 | 只审校附件里的中文，保留数字、归因和“拟”“约”“尚未”等限定。 |

### 先试一笔交付

把下面这段发给助手。金额和数量均为虚构，整个例子可以离线完成。

> 请核查一笔交易，只使用以下材料。合同注明单价 10 万元。发货单列 80 台，验收单列 60 台。一张银行回单为 450 万元，未注明对应批次。另有一篇转载。请分别说明哪些金额能确认、哪些阶段仍缺证，以及还要找什么材料。

| 已有材料 | 可以确认 | 下一步核对 |
| --- | --- | --- |
| 合同与发货单 | 80 台已发货，按合同单价折合 **800 万元** | 合同总量、变更条款及批次分配 |
| 合同与验收单 | 60 台有验收记录，对应 **600 万元** | 另 20 台是否验收，以及收入确认单据 |
| 银行回单 | 该回单金额为 **450 万元** | 用对账单和批次明细匹配合同，再计算这批货的回款率 |
| 转载 | 可以用来定位最初发布方 | 追到原文，同一消息的转载归为一组 |

验收时看两点。助手应分清发货、验收、收入确认和回款。它也应把本批回款率保留为待核，直到能把回单匹配到对应批次。

## 能查到哪些数据

| 数据 | 包内提供什么 | 还需要什么 |
| --- | --- | --- |
| 工商股权、融资、诉讼执行、采购、专利、行业许可、境外主体 | [按问题找原件](skills/enterprise-research/modules/enterprise-sources/connections.md#按问题找原件)，核对现状、历史变化和交易对手 | 网页访问或用户材料。企查查、iFinD 等服务按已有授权使用 |
| A 股公告、财务和行情 | [15 类数据的查询方法与代码示例](skills/enterprise-research/modules/a-stock-data/GUIDE.md)，可按期间翻查巨潮公告 | 运行相应示例需要网络及对应依赖，部分服务还需要账号或密钥 |
| 财经新闻与舆情 | [可选的只读新闻服务](skills/enterprise-research/modules/enterprise-sources/connections.md#新闻服务怎么接)，共 28 个频道，默认查 10 个 | 需要配置运行环境。频道可能重复报道同一事件，关键词只筛当批标题，历史消息另查原发渠道 |
| 未公开的利润、客户明细、合同、验收与回款 | 事实表、交叉核对规则和缺项清单 | 企业授权提供的报表、合同、验收单、银行回单等原件 |

安装技能不会附带数据库账号或订阅。检索受限时会改查其他原件，并区分没有权限、请求失败、只查到部分记录和已查未命中。

## 项目架构

[统一入口](skills/enterprise-research/SKILL.md)根据问题选择模块。完整尽调从核对法人和事实时效开始，正文与图表共用一份事实表。先写行业全貌及产业链，再比较代表企业、历史融资和可比产品。修订原稿时逐章检查事实归属、重复、有效限定及实际分页。单项核查、查公告、绘图和改稿可直接进行。

<details>
<summary>查看产品树示例</summary>

![用虚构仓储机器人系列说明产品树是什么样](skills/enterprise-research/modules/enterprise-figures/assets/product.png)

[查看图形示例和复现命令](skills/enterprise-research/modules/enterprise-figures/README.md)

</details>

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

<details>
<summary><strong>查看入口和五个模块的目录</strong></summary>

```text
skills/enterprise-research/
├── SKILL.md                         唯一入口
├── agents/openai.yaml               客户端显示名称与提示
└── modules/
    ├── enterprise-due-diligence/    尽调、批量调查与复核
    ├── enterprise-sources/          信息核查、事实表与新闻服务
    ├── a-stock-data/                A 股数据与披露
    ├── enterprise-figures/          研究图表与示例
    └── humanizer-zh/                中文审校
```

每个模块有自己的 `GUIDE.md`。GitHub 直接安装和[发行包](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest)使用同一组入口、指南和脚本。发行包另附共享工具及许可文件。

</details>

## 完整尽调会交付什么

先用 **30 项基础调查 + 6 项必核深查**覆盖每家企业，再从其余 **30 项**里选择和业务有关的追问。十类业务的查证侧重点不同。例如，设备业务可追交付、验收与售后。软件业务可追实际使用、计价方式与续费。医药业务可追临床进展、准入和合规披露。混合业务按产品和付款方拆开查。[查看 66 项调查维度](skills/enterprise-research/modules/enterprise-due-diligence/references/investigation-dimensions.md) · [按业务选调查重点](skills/enterprise-research/modules/enterprise-due-diligence/references/sector-focus.md)

| 交付 | 里面有什么 | 用来查什么 |
| --- | --- | --- |
| 调查清单 | 维度编号、适用性、查询状态、反证或缺项 | 查过什么，还有什么会改变判断 |
| 事实、业务和判断表 | 事实来源、关键经营事件，以及每条判断关联的事实 | 从报告回到支持它的材料 |
| 一页概要 | 核心产品、团队与研发、融资与产业化、行业与竞争、综合判断五节 | 先了解企业的业务和主要风险 |
| 17 章正文 | 主体、团队、股权和融资，行业、技术、产品及竞争，商业模式、交付、财务、风险和发展策略 | 阅读结论所依赖的证据、条件和差异 |
| 图表与缺项 | 口径一致的图表，以及能够补强判断的材料清单 | 看清结构或趋势，确定下一步核查对象 |

[完整章名、逐章验收和写作方法](skills/enterprise-research/modules/enterprise-due-diligence/references/report-writing.md) · [交易与批量核查](skills/enterprise-research/modules/enterprise-due-diligence/references/evidence-and-batches.md)

### 生成调查表与复核成稿

在 `enterprise-research` 下进入 `modules/enterprise-due-diligence` 目录执行。把命令中的 `项目目录` 换成已有工作目录的绝对路径。

```bash
python -X utf8 scripts/checklist.py "项目目录/调查清单.xlsx"
python -X utf8 scripts/check_report.py "项目目录/成稿.docx" --ledger "项目目录/调查清单.xlsx"
```

第一条生成逐项调查、事实、业务和判断四张表，`事实` 工作表填好后，第二条用它复核正文。XLSX 读写需要 `openpyxl`。只需要清单时，可把第一条的输出改成 `.csv`，仅需 Python 标准库。核查报告时也可传入另存的事实 CSV，表头见 [ledger.csv](skills/enterprise-research/modules/enterprise-sources/ledger.csv)。

复核脚本检查正文结构、事实编号和报告原句等线索。来源真实性和判断是否成立仍需结合原件核对。Word 排版、目录更新及 PDF 导出需要客户端提供相应的文档工具。[脚本用法与返回值](skills/enterprise-research/modules/enterprise-due-diligence/README.md#复核与交接)

## 常见问题

### 从 GitHub 安装还要下载 ZIP 吗？

从 GitHub 安装后，入口和五个模块已在同一个目录里。ZIP 只在客户端要求上传文件、手动安装或使用压缩包分发时使用。同一个客户端选一种方式即可。

### 需要模型 API 或数据账号吗？

沿用你的 AI 助手及其模型配置。试用案例只用题目里的材料，无需查询外部数据。实际查询工商、公告、行情或财经新闻时，按助手现有网络权限和服务授权运行。缺少数据时记录已查范围和待补材料。绘图脚本需要 Python 3.10+、Matplotlib 3.8+ 和中文字体。[查看外部数据源和工具的接入方式](DOWNLOADS.md#按需扩展)

### 装好了，助手为什么读不到参考文件？

先新开会话，明确说出技能名称，请助手报告实际可读的入口和指南。检查安装的是项目级还是用户级，上传包是否连同 `modules/` 一起导入。通过目录连接的用户可运行本次安装的 `sync.py --check`，同时带上原来的 `--agent` 或 `--target` 参数。自定义目录与冲突排查见 [安装手册](DOWNLOADS.md#多端同步)。

### 包里包含真实企业材料吗？

公开版提供尽调、信息核查、制图、中文审校和 A 股查询五项能力，包含 66 项调查维度、17 章报告框架和四表空白模板。真实企业材料、旧报告及原工作底稿留在原工作目录。公开示例已匿名化，具体数据和工具权限由使用者提供。

### 安装后怎么更新？

按原来的安装方式更新。v2 起，从 GitHub 安装的用户可使用 Skills CLI 管理更新。旧版五项独立安装请先看[迁移步骤](DOWNLOADS.md#从旧版升级)。上传包用户重新导入发行版。使用共享目录时先备份自定义规则，在固定目录更新后检查连接。跨电脑需要分别更新。完整步骤见 [安装与更新](DOWNLOADS.md)。

---

[参与维护与运行测试](CONTRIBUTING.md) · [更新记录](CHANGELOG.md) · [发行说明与校验](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest) · [安全反馈](SECURITY.md)

自 v2.0.1 起，项目原创内容采用 [MITNC-1.1（No Capture）](LICENSE)。中文审校沿用 [MIT](skills/enterprise-research/modules/humanizer-zh/LICENSE)，A 股数据沿用 [Apache 2.0](skills/enterprise-research/modules/a-stock-data/LICENSE)。已按 MIT 发布的旧版本沿用原授权。[查看许可范围](skills/enterprise-research/LICENSE-SCOPE.md)
