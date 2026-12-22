<img src="cover.svg" alt="企业研究与尽调 · Enterprise Research Skills" width="100%">

<div align="center">

**[从 GitHub 安装](#第一次使用)　 · 　[办公客户端上传包 ↗](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research.zip)　 · 　[安装与多端同步](DOWNLOADS.md)　 · 　[查看示例](#先试一笔交付)　 · 　[发行说明与校验](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest)**

</div>

# 企业研究与尽调 Skills

从一条“签约”消息查到实际交付，从一张企业名单整理出逐家可复核的经营判断。适合查未上市企业、更新已有报告，也适合只查一个数字。

| 研究范围 | 用在哪里 |
| :--- | :--- |
| **66 个调查问题** | [30 项基础调查、30 项按业务选用、6 项必核深查](skills/enterprise-due-diligence/references/investigation-dimensions.md) |
| **10 类业务** | 按[交付物、付款方和经营阶段](skills/enterprise-due-diligence/references/sector-focus.md#十个业务大类)选题，多业务可以组合 |
| **17 章报告** | [一页五节概要与正文](skills/enterprise-due-diligence/references/report-writing.md#封面概要与目录)，从产品、技术和交易写到利润、现金与风险 |
| **15 类 A 股与市场数据** | [公告、财务、行情、研报与其他市场数据](skills/a-stock-data/SKILL.md)，按实际问题查上市交易方披露 |
| **6 种标准图** | [产品树、流程、分层、柱形、折线、环形](skills/enterprise-figures/README.md#制图参数)，保留可编辑 SVG 和 PNG |

## 第一次使用

五项技能共用同一套规则。选择一种安装方式即可。已经安装过同名技能的用户，先备份自己的改动，避免重复导入。

### 从 GitHub 直接安装

已安装 Node.js 和 Git 时，在项目目录运行下面一行。按提示选择使用的 Agent 和安装范围，无需手动下载或解压。

```sh
npx skills add hzy2987147618-lab/enterprise-research-skills --skill "*"
```

只想先看有哪些技能，可运行 `npx skills add hzy2987147618-lab/enterprise-research-skills --list`。按模块安装时，把 `"*"` 换成所需的技能名。例如 `enterprise-due-diligence` 负责完整报告，`a-stock-data` 负责 A 股查询。已有本地定制的目录不要直接覆盖。

### 在办公客户端添加

千问办公、WorkBuddy、豆包办公等客户端提供上传入口时，[下载 enterprise-research.zip](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research.zip)。能接收 ZIP 时直接选择原文件，要求文件夹时解压并选择包含 `SKILL.md` 的 `enterprise-research` 目录。保留 `modules`，里面是同样五项技能的指南和工具。

Codex、Pi、DeepSeek Harness、Claude Code 等也能通过[共享目录](DOWNLOADS.md#多端同步)读取这些文件。手动连接后，新开会话检查能否打开模块。模型、数据权限和文档工具按客户端实际配置使用。

<details>
<summary><strong>让多个本地助手共用一份文件</strong></summary>

把解压后的 `enterprise-research` 文件夹放到固定位置，在其中打开终端，只保留自己使用的客户端名称。需要 Python 3.10+，无需克隆仓库。

```sh
python sync.py --agent qwenwork workbuddy codex pi deepseek claude
python sync.py --agent qwenwork workbuddy codex pi deepseek claude --check
```

遇到已有同名技能或旧模块时，脚本会列出冲突并保留原件。已用源码安装的用户可继续原地更新。[连接规则与更新方法](DOWNLOADS.md#多端同步)

</details>

## 先试一笔交付

复制下面这段话即可测试。全部数字均为虚构，**无需联网**。

> 只用下面几项材料核实这笔交易。合同写明单价 10 万元，发货单为 80 台，验收单为 60 台，银行回单为 450 万元，未注明对应批次。另有一篇转载。请列出可以确认的金额和还缺的凭据。

| 记录 | 可以确认 | 还缺什么 |
| --- | --- | --- |
| 发货单 | 发出 80 台，按合同单价折合 800 万元 | 合同总量及后续变更 |
| 验收单 | 60 台有验收记录，折合 600 万元 | 另 20 台的验收情况及收入确认依据 |
| 银行回单 | 回单金额为 450 万元 | 匹配合同、批次和对账单后，才能算这批货的回款率 |

如果助手直接给出 **75% 的回款率**，它假定了 450 万元全部对应这批已验收设备。核查时先找能支持这一步的证据。同一消息的转载也只算一次。

## 一套技能能做什么

**查一件事时直接给核查结果，做完整尽调时每家交一份报告。** 有旧稿时沿用能复核的内容，优先查有变化、相互矛盾或缺证的事项。

| 交给助手的任务 | 它会怎么查 | 你能拿到什么 |
| --- | --- | --- |
| [识别主体与核实消息](skills/enterprise-sources/README.md) | 区分品牌、法人、曾用名和实际签约方。向股东、客户及交易对方反查，追到首次披露、更正和后续结果 | 一条条有编号的事实，注明期间、口径、证据位置、冲突与缺项。转载归在同一组 |
| [A 股公告与财务反查](skills/a-stock-data/SKILL.md) | 从上市股东、客户或供应商的披露追查交易，区分同名证券、公告与更正、合并与单体口径 | 可定位的披露记录和财务明细，列明未确认的履约阶段。代码参考按 15 个数据层读取 |
| [判断业务走到哪一步](skills/enterprise-due-diligence/README.md) | 按产品线追问谁使用、谁采购、谁付款、按什么计价。分开看样机、试用、量产、发货、验收、收入与到账 | 产品、客户和交付进度表，说明已有证据支持到哪一步 |
| [做单家或批量尽调](skills/enterprise-due-diligence/SKILL.md) | 核清每家 36 个必查问题，再选与业务相关的深查项。对照同行、成本、产能和现金，找可能推翻结论的事实 | 一页五节概要和 17 章正文。批量任务保留原名单行号、去重关系与逐家进度 |
| [看股权与经营数据](skills/enterprise-figures/README.md) | 分开现有投资、历史退出和分支机构。直接持股、表决权与穿透权益分列，分母不清时保留表格 | 可以复核的表格。数据符合条件且有绘图环境时，输出可编辑 SVG 和预览 PNG |
| [修订与中文审校](skills/humanizer-zh/SKILL.md) | 先分清局部批注和贯穿全文的口径。删空话以后，再核对数字、单位、时点、否定、条件及归因 | 保留原意的改稿，事实变化同步检查概要、图表与结论。没证据的部分不会补成事实 |

### 重点看哪些经营风险

每家都要查收入和利润质量、现金能支撑多久、营运资金占用、融资条款与退出义务、争议与处罚，以及哪些变化会推翻当前判断。例如，订单延迟一季时，先确认哪笔验收和回款会受影响，再看对应月份是否有债务到期。缺少付款节点或现金余额时，列出要补的材料，避免给出没有依据的月份。

[查阅 66 项问题](skills/enterprise-due-diligence/references/investigation-dimensions.md) · [查看完整章名与写法](skills/enterprise-due-diligence/references/report-writing.md) · [按业务选择调查重点](skills/enterprise-due-diligence/references/sector-focus.md)

<details>
<summary><strong>查看产品树与可复制的任务示例</strong></summary>

![虚构的仓储机器人产品树](skills/enterprise-figures/assets/product.png)

**完整尽调**　研究【企业全称】，截至【日期】。按产品线核查采购、验收和回款，追查上市交易方披露，按 17 章生成中文报告。缺失的关键证据集中写明所需材料和用途。

**批量更新**　沿用名单原始行号，按法人去重。保留已核实且仍有效的事实，补查截止日后的更正和进展，逐家列明交付状态。

**股权制图**　先分开直接持股、穿透受益和表决权。只对同一法人、同一时点和同一分母画构成图，口径不齐就列表。

**中文审校**　删掉重复的评价，逐项核对数值、单位、日期和披露方。保留“拟”“约”和“尚未”的原意。

</details>

## 生成空白调查表

在尽调模块目录运行下面一行。源码安装进入 `skills/enterprise-due-diligence`，上传包进入 `modules/enterprise-due-diligence`。输出文件保存在项目工作目录，把命令中的 `项目目录` 换成已有目录的绝对路径。

```sh
python scripts/checklist.py "项目目录/调查清单.xlsx"
```

XLSX 需要 openpyxl。工作簿含逐项调查、事实、业务和判断四张表，可按事实编号追溯报告结论。只要清单时改用 `.csv`，仅需 Python 标准库。已有同名文件时脚本停止，保留手工填写的记录。

## 更新与复核

共用目录的助手读取同一份规则，上传型客户端保存自己的副本。更新前备份本地改动，保持共享目录路径不变，上传型客户端重新导入同一个 ZIP。新开对话跑一遍上面的交付案例。多台电脑可以对照发行页的 SHA-256 校验值。

查询服务、脚本和 Word/PDF 导出依赖实际可用的环境。[安装、可选扩展与故障排查](DOWNLOADS.md) · [测试和贡献](CONTRIBUTING.md) · [版本记录](CHANGELOG.md) · [安全反馈](SECURITY.md)

本项目原创内容采用 [MIT 许可](LICENSE)。中文审校保留[原作者的 MIT 声明](skills/humanizer-zh/LICENSE)。A 股数据模块沿用 [Apache 2.0](skills/a-stock-data/LICENSE)，保留作者署名及改动说明。第三方数据与扩展按各自许可和权限使用。
