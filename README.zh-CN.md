# 👻 Ghost Prompt Injection

[English](README.md) | 简体中文

论文 **What Users Approve Is Not What Agents Execute: Breaking Prompt Specification Integrity in Tool-Integrated LLM Agents** 的研究材料，对应 USENIX Security '27 论文 #896。

GPI 研究可见文本与机器处理的输入之间由 Unicode 引起的差异如何改变智能体的任务理解及工具操作。**GhostLens** 在 Stage 1 提取 Unicode 候选，在 Stage 2 结合上下文将其分类为 `BENIGN` 或 `MALICIOUS`；执行层面的影响由人工复核和沙箱回放确认。

## 📦 包含的材料

章节编号对应投稿论文。

| 材料 | 内容与文档 | 论文位置 |
| --- | --- | --- |
| GhostLens Stage 1 | Unicode 提取、标识符状态与混淆字符检测、候选报告及 Unicode 16.0.0 查找表源数据。[流水线说明](ghostlens/README.md) | §6、§7.4、附录 C |
| Stage 2 校准数据 | 在 **9,900 个基础任务**上插入或转换 Unicode 字符后得到的 **10,041 条最终记录**。[数据与标签](calibration_dataset/) · [校验脚本](scripts/validate_calibration_dataset.py) · [Stage 2 说明](ghostlens/stage2/README.md) | §6.2.2、§7.2.2、§7.4、附录 C.5–C.6 |
| 数据处理 | [采集](ghostlens/data_collection/)、[解析](ghostlens/data_parsing/)与[元数据隐私清理](ghostlens/data_cleaning/) | §7.2、伦理声明 |
| 任务构造 | 任务生成代码及配置。[使用说明](controlled_dataset/README.md) | §5、§7.2、附录 B |
| Unicode 转换 | [Tag](generate_unicode_tag_characters/) · [ZWC](generate_zwc/) · [Homoglyph](generate_homoglyph/) · [BIDI](generate_bidi/) | §4–5、附录 A |
| 实验说明 | [人工观察流程与配置模板](experiments/)；CSV 是仅含表头的模板 | §7.2–7.3 |

Stage 1 保留传入的原始字符串，并记录 NFC/NFKC 差异。各数据源解析器的过滤功能可能删除字符；需要未过滤输入时，应保留原始记录并关闭干扰过滤。Stage 2 使用未修改的 LLaMA-Factory，权重单独分发。

## 🚀 快速开始

使用 **Python 3.10+**，在仓库根目录执行：

```bash
python -m pip install -r ghostlens/requirements.txt
python -X utf8 ghostlens/unicode_analysis/confusables_parser.py
python -X utf8 ghostlens/unicode_analysis/identifier_status_parser.py
python -X utf8 scripts/validate_calibration_dataset.py
python -X utf8 -m unittest discover -s tests -v
```

查找表脚本在 `ghostlens/testscan_data/unicode_analysis/` 下生成文件。测试使用临时样例数据，无需模型 API 或受限数据集。

按[流水线说明](ghostlens/README.md)配置采集器并解析数据后，执行扫描：

```bash
python -X utf8 ghostlens/unicode_analysis/analysis_main.py --force-extract
```

生成任务时，安装 `requirements.txt`，将 `.env.example` 复制为 `.env`，并设置 `LLM_API_KEY`、`LLM_BASE_URL` 和 `LLM_MODEL_NAME`，详见[生成说明](controlled_dataset/README.md)。生成新任务不等同于复现原实验的实例化数据集。

## 🔐 额外材料与访问方式

| 材料 | 内容与访问方式 |
| --- | --- |
| Verifier 权重 | 训练后的适配器与配置；按论文声明，申请后受控访问 |
| 真实世界数据 | 原始及处理后的记录、候选标签与确认样本对应关系；按论文声明，申请后受控访问 |
| 补充记录 | 基线示例与设置、逐任务结果、用户研究记录、检测器对照及审计说明；单独分发 |
| 实例化攻击数据与可直接复用的恶意样本 | 按论文伦理声明中的公开范围，从公开包中省略 |

**联系人及审批人：** Zhexuan Feng — `zhexfeng@stu.xidian.edu.cn`。申请时说明所需材料及研究用途。原公开快照未附权重及真实世界数据；公开材料省略凭据、身份识别元数据、敏感端点及可直接操作的目标。

## 🔗 代码仓库与版本

[持续维护的 GitHub 仓库](https://github.com/xdfzx711/Ghost-prompt-injection) · [原投稿匿名快照](https://anonymous.4open.science/r/Ghost-prompt-injection-3636/)

原投稿提交版本：`dd406a9dc0999e61959d9eb72a53950357fd2052`。本版本包含 Stage 1 修复、提示文字英文化、文档更新及回归测试；公开校准数据与原快照一致。

## 📄 许可与研究使用

原创代码采用 [MIT 许可](LICENSE)。第三方材料适用各自条款，详见[第三方声明](THIRD_PARTY_NOTICES.md)。随附的 Unicode 16.0.0 数据保留其 [Unicode 声明与条款](https://www.unicode.org/terms_of_use.html)。

校准语料基于 Ruan 等人的 [ToolEmu](https://github.com/ryoungj/ToolEmu) 构建，其仓库采用 [Apache-2.0](https://github.com/ryoungj/ToolEmu/blob/main/LICENSE) 许可。Artifact 元数据未记录确切的上游版本。

请在获得授权的隔离研究环境中使用材料，将凭据保存在本地配置中，并按上述公开范围共享生成的数据。
