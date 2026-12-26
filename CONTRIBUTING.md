# Contributing · 参与贡献

Open an issue for unclear explanations, semantic errors, or missing exercises. Include the lesson link, the sentence or example involved, and the expected behavior.

欢迎通过 Issue 反馈讲解不清楚、语义错误或练习缺失。请附课程链接、相关段落或示例，以及你预期看到的结果。

For a pull request, update both editions if possible. Use the same IRIs and expected values across languages. Run `python examples/tool-library/run.py --check` after changing runnable material. Cite relevant specifications when adding or correcting semantic claims.

提交 PR 时请尽量同步两种语言。两版共用 IRI 和预期结果。修改可运行材料后执行 `python examples/tool-library/run.py --check`。新增或修正语义说明时请附相关规范链接。

Run `python examples/check_book.py` from the repository root to check navigation, local anchors, shared snippets and Primer links. If you change the full example, run both [HermiT checks](examples/owl2/README.md#english), including the offline exercise.

在仓库根目录运行 `python examples/check_book.py`，检查双语导航、站内锚点、共享片段和 Primer 链接。修改完整案例时，运行[两组 HermiT 检查](examples/owl2/README.md#简体中文)，包括离线练习。

## 进阶练习 · Advanced exercises

在仓库根目录执行以下命令。将 jar 路径换成本机路径。[待修模型](examples/model-clinic/starter.ttl)故意失败 B、C、E、F，参考解要全部通过。更新周报快照时，同步检查[离线实验](examples/loans/report.html)和[课程数据](examples/loans/loans.ttl)。开源项目导读使用带提交 SHA 的具体文件链接。更新引用时，在两个版本中同步行号，核实代码、适用条件和练习答案。

Run from the repository root with your local jar path. The [starter](examples/model-clinic/starter.ttl) must fail B, C, E and F. The reference model must pass every check. Keep the [offline lab](examples/loans/report.html) synchronized with [the loan data](examples/loans/loans.ttl). Pin source readings to specific files and commit SHAs. When updating a source, check the relevant lines, assumptions and exercise results in both editions.

~~~sh
python examples/fieldwork/check.py
python examples/loans/check.py
java -cp /path/to/robot.jar examples/model-clinic/CheckRepair.java examples/model-clinic/solution.ttl
~~~

第四阶段用 `python examples/fulfillment/test_lab.py` 验证数据映射、推理、授权、库存事务和供应商练习。若修改 Agent 提示或模型，按[运行手册](examples/fulfillment/README.md#简体中文)另跑本地模型评测并注明模型标签和未通过的问题。只提交合成样例。

For Stage 4 run `python examples/fulfillment/test_lab.py` for mappings, inference, authorization, reservations and onboarding. When changing prompts or models, run the separate [local model evaluation](examples/fulfillment/README.md#english) and report the model tag and missed cases. Commit synthetic fixtures only.
