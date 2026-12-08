# Ghost Prompt Injection

[English](README.md) | 简体中文

本仓库提供论文 *What Users Approve Is Not What Agents Execute: Breaking Prompt Specification Integrity in Tool-Integrated LLM Agents* 的研究材料，对应 USENIX Security '27 论文 #896。

Ghost Prompt Injection（GPI）利用渲染文本与机器实际处理的字符序列之间由 Unicode 引起的差异。这些差异可能改变智能体理解的任务规范，并进一步影响工具参数或外部操作。Prompt/Specification Integrity（PSI）要求用户授权的任务规范与智能体执行的任务规范在目标、操作对象、约束和关键参数等安全关键字段上保持一致。

GhostLens 分两个阶段审查这些差异。Stage 1 提取 Unicode 证据并生成候选记录。Stage 2 结合上下文，将候选记录分类为 `BENIGN` 或 `MALICIOUS`。执行层面的影响通过人工判定和沙箱回放确认。

## 代码仓库与版本

本 artifact 包包含下文列出的代码、公开校准数据及文档。GitHub 用于持续维护代码，原匿名链接用于核对论文投稿时的材料快照。

| 项目 | 对应信息 |
| --- | --- |
| 持续维护的代码仓库 | [GitHub](https://github.com/xdfzx711/Ghost-prompt-injection) |
| 原投稿匿名 artifact | [匿名仓库](https://anonymous.4open.science/r/Ghost-prompt-injection-3636/) |
| 原投稿对应版本 | `dd406a9dc0999e61959d9eb72a53950357fd2052` |

本发布版本基于原投稿版本，包含 Stage 1 修复、提示文字英文化、文档更新及回归测试。公开校准数据与原投稿快照保持一致。

## 本仓库包含的材料

以下材料包含在本包中，章节编号对应投稿论文。单独分发材料的访问方式见下节。

| 材料 | 内容与位置 | 论文对应位置 |
| --- | --- | --- |
| GhostLens Stage 1 | 码点提取、标识符状态与混淆字符检测、Unicode 类型分类、候选报告生成、Unicode 16.0.0 数据、查找表生成脚本及文档，见 [ghostlens/](ghostlens/) | §6、§7.4、附录 C |
| Stage 2 校准数据与文档 | 在论文所述 9,900 个基础任务上插入或转换 Unicode 字符后得到的 10,041 条最终校准记录。数据格式及标签说明见 [calibration_dataset/](calibration_dataset/)，另提供[校验脚本](scripts/validate_calibration_dataset.py)和 [Stage 2 文档](ghostlens/stage2/README.md) | §6.2.2、§7.2.2、§7.4、附录 C.5–C.6 |
| 数据采集与解析代码 | 面向 GitHub、Reddit、Twitter/X、GodOfPrompt、HTML 及结构化 API 来源的采集和解析代码，见 [data_collection/](ghostlens/data_collection/) 和 [data_parsing/](ghostlens/data_parsing/) | §7.2 |
| 隐私清理代码 | 清理元数据并保留安全相关内容字符串，见 [data_cleaning/](ghostlens/data_cleaning/) | §7.2、伦理声明 |
| 受控数据集构造代码 | 任务生成代码与配置说明，见 [controlled_dataset/](controlled_dataset/) | §5、§7.2、附录 B |
| Unicode 转换工具 | Tag 插入见 [generate_unicode_tag_characters/](generate_unicode_tag_characters/)，零宽字符插入见 [generate_zwc/](generate_zwc/)，同形异码字符替换见 [generate_homoglyph/](generate_homoglyph/)，BIDI 顺序控制见 [generate_bidi/](generate_bidi/) | §4–5、附录 A |
| 使用与复现说明 | 安装与流水线文档、人工观察流程和配置记录模板，见 [experiments/](experiments/)。配置 CSV 是用于记录实验设置的仅含表头的模板 | §7.2–7.3 |

Stage 1 检查传入的原始字符串，并记录 NFC/NFKC 规范化前后的差异。候选记录保留后续验证所需的证据。各数据源解析器的过滤设置会影响哪些字符进入扫描器，流水线文档说明了如何保留原始采集记录，以及如何配置解析过程以保留 Unicode 信息。 [GhostLens 文档](ghostlens/README.md)

Stage 2 使用 LLaMA-Factory 进行训练和评估，研究中未修改该框架的源码。本仓库包含校准数据与 Stage 2 文档，权重的访问安排见下节。

## 额外材料与访问方式

| 材料 | 内容与原投稿公开范围 | 访问方式 |
| --- | --- | --- |
| 训练后的 verifier 权重 | 训练后的 verifier 适配器及配套配置。论文声明按申请受控访问，公开快照未附权重 | 单独分发，采用受控访问；联系 Zhexuan Feng 申请获取 |
| 真实世界数据集 | 采集与处理后的记录、候选标签及确认样本对应关系。论文声明按申请受控访问，公开快照未附该数据集 | 单独分发，采用受控访问；联系 Zhexuan Feng 申请获取 |
| 补充示例与实验记录 | 对应 rebuttal 的支撑材料，包括基线输入示例与设置、逐任务结果、用户研究记录、检测器对照及审计说明 | 与本代码包分开提供；联系 Zhexuan Feng 获取对应文件及其访问安排 |
| 实例化的受控攻击数据集与可直接复用的恶意样本 | 按原定公开范围从公开快照中省略 | 因双用途风险从公开包中省略，理由见论文伦理声明 |

**受控访问联系人及审批人**为 Zhexuan Feng，邮箱为 `zhexfeng@stu.xidian.edu.cn`。

申请时请说明所需材料及研究用途。Zhexuan Feng 负责审核申请并告知适用的访问安排。Verifier 权重和真实世界数据集的受控访问范围遵循论文关于敏感性和双用途风险的说明。公开包省略身份识别信息、凭据、敏感端点和可直接操作的目标。

## 快速开始

以下命令均在仓库根目录执行。先安装 Stage 1 依赖并生成 Unicode 查找表。

```bash
python -m pip install -r ghostlens/requirements.txt
python ghostlens/unicode_analysis/confusables_parser.py
python ghostlens/unicode_analysis/identifier_status_parser.py
```

使用只读校验工具检查公开的 Stage 2 校准数据集。

```bash
python scripts/validate_calibration_dataset.py
```

采集、解析、过滤与去重、隐私清理及扫描的操作步骤见流水线文档。将相应的 `*_config_example.json` 复制为不含 `_example` 的本地配置文件，并在本地填写凭据。 [GhostLens 流水线说明](ghostlens/README.md)

若要生成受控良性任务，先安装依赖并复制环境变量模板。在 POSIX 系统中，将 `copy` 替换为 `cp`。

```bash
python -m pip install -r requirements.txt
copy .env.example .env
```

在本地 `.env` 文件中为所用 LLM 端点配置 `LLM_API_KEY`、`LLM_BASE_URL` 和 `LLM_MODEL_NAME`，然后运行生成程序。

```bash
python controlled_dataset/generate_benign_tasks.py
```

生成程序会产生新的任务输出。复现原实验中实例化的任务数据集需要原始生成环境和输入。 [受控数据集文档](controlled_dataset/README.md)

## 研究使用与许可

请在获得授权的隔离研究环境中使用这些材料。涉及外部账号、端点、工具或用户的实验需要取得其明确授权。凭据保存在本地配置文件中，共享生成的数据时遵循上述公开范围。

原创代码采用 MIT 许可。第三方数据、软件及其他材料继续适用各自的许可与条款。 [仓库许可](LICENSE) · [第三方声明](THIRD_PARTY_NOTICES.md)

仓库内的 `confusables.txt` 和 `IdentifierStatus.txt` 属于 Unicode Security Mechanisms 数据，版本为 16.0.0。再分发时保留其版权和来源声明。 [Unicode 条款](https://www.unicode.org/terms_of_use.html)

论文说明校准语料基于 Ruan 等人的 ToolEmu 工具使用基准构建。该上游仓库采用 Apache-2.0 许可。本 artifact 的元数据未记录研究所用的确切上游版本。复用的第三方材料仍适用其相应许可与署名要求。 [ToolEmu 仓库](https://github.com/ryoungj/ToolEmu) · [上游许可](https://github.com/ryoungj/ToolEmu/blob/main/LICENSE)
