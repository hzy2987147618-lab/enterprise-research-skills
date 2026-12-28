# 参与维护

针对可复现的问题提交修改，写清原来的行为、预期结果和验证方式。只使用虚构且最小的样例。保留作者许可和用户定制边界，真实报告及截图不要提交。

## 先改负责这项行为的文件

| 想改什么 | 维护入口 |
| --- | --- |
| 技能触发、任务分工与交接 | [统一入口](skills/enterprise-research/SKILL.md) 与相应模块的 GUIDE.md |
| 维度、章节、制图 | [维度库](skills/enterprise-research/modules/enterprise-due-diligence/references/investigation-dimensions.md)、[章名表](skills/enterprise-research/modules/enterprise-due-diligence/references/report-writing.md) 和 [制图参数](skills/enterprise-research/modules/enterprise-figures/README.md) |
| 客户端路径与安装方式 | [连接脚本](sync.py)、[插件清单](.claude-plugin/marketplace.json) 和 [安装说明](DOWNLOADS.md) |
| 打包和离线回归 | [打包脚本](package.py) 与 [测试](tests/test_release.py) |

## 本地验证

在仓库根目录使用 Python 3.10+。测试本身不安装任何客户端。模拟目录只在临时位置创建，无需账号或 API。

```sh
python -B -X utf8 tests/test_release.py -v
```

验证同名保护、连接去重、更新可见性、清单、标题顺序、事实表和安装包入口。额外手工复查下面两件事。

- 直接持股和表决权混用或时点不同时，应保留表格。将“本季拟追加约 12 万，不排除延期”改写后，保留金额、约数、时间和可能性，不添加币种或用途。
- 按照首页匿名例，保持 80 台发货、60 台验收和 450 万元回单三个口径。缺少批次匹配不能计算本批回款率。

## 准备版本

更新版本记录和插件版本。用 `git status --short` 和 `git diff --cached` 逐项检查文件、名称、元数据和授权。打包只读取当前 Git 提交，未提交的变更不会进入 ZIP。提交后在干净的检出目录复测，再运行以下命令。

```sh
python -B -X utf8 package.py ../release-output
```

输出目录须为新路径。发布前检查唯一的 enterprise-research.zip、五个模块的指南、同步脚本、许可范围说明、各模块的许可文件和 SHA256SUMS.txt。检查工作流只读，不会自动提交、打标签或发布。
