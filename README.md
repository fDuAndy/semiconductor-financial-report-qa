# 集成电路半导体财报问答知识库

基于10家A股上市公司2025年年度报告全文建立的本地检索问答库，覆盖芯片设计、晶圆制造、半导体设备和封装测试。报告原文均来自巨潮资讯官方披露文件；每个检索片段记录公司、证券代码、报告年度、原PDF文件、PDF页码和官方链接。

## 本地运行

在仓库根目录执行：

```powershell
python -m pip install -r requirements.txt
python download_reports.py
python build_corpus.py
python app.py
python evaluation/run_evaluation.py teacher_feedback_fused
```

打开 `http://127.0.0.1:8765`，输入公司名、指标或年报主题。页面使用BM25关键词检索与TF-IDF稀疏向量检索，通过RRF（k=60）融合排名；证据卡片显示两路排名、融合分数、PDF页码和原文链接。系统采用摘录式答复，不调用生成模型；跨公司问题逐家公司检查召回，有缺项时明确提示。比较、同比和比例题应按原表单位核对后再计算。

## 项目文件

- `reports/`：运行下载脚本后存放10份官方年报PDF；PDF原件不提交到仓库。
- `reports/report_inventory.csv`：PDF页数、文件大小、SHA-256、提取字符数和空白页数量。
- `sources.json`：公司、产业链环节、原文件名和巨潮资讯来源链接。
- `build_corpus.py`：逐页提取文本并按约800字符、120字符重叠切块。
- `corpus/chunks.jsonl`：带来源和页码字段的检索语料。
- `app.py`：本地检索问答页面。
- `ui.html`：本地问答页面界面。
- `download_reports.py`：按官方链接下载缺失年报PDF。
- `evaluation/`：10题、逐题召回与来源、人工答案评价、基线及BM25融合结果、一页结论和页面截图（`evaluation/screenshots/`）。
- `evaluation/run_evaluation.py`：用同一组题重跑融合检索，并将召回、页码出处和人工评价保存到JSON。
- `方向A作业问答地图_集成电路半导体版.md`：半导体样本和10题测试设计。

## 使用边界

年报表格的PDF文本提取可能出现列错位、单位与数值分离或跨页断行。涉及财务数字的答案应回看原PDF对应页，并确认合并或母公司口径、币种、单位、调整前后数据和报告期间。检索命中只代表找到候选证据，不代表答案已核实。PDF页码为阅读器页序；如需印刷页码，应回到原件核对。

`evaluation/assessment.json`记录了10道开发用例的人工核验结果：7题通过、1题部分通过、2题未通过；该结果不是独立测试准确率。`evaluation/方向A一页结论.pdf`和`evaluation/screenshots/`可用于作业展示。原始财报PDF由`.gitignore`排除；请保留来源清单、下载脚本、处理语料和评测记录。

