# 第十四章　在 Protégé 中检查推理结果

[English](../../en/book/14-protege.md) · [学习路线](../../../README.zh-CN.md)

1. 下载适合你操作系统的 [Protégé Desktop](https://github.com/protegeproject/protege/releases)。
2. 用文本编辑器复制 [ontology.ttl](../../../examples/tool-library/ontology.ttl)，另存为临时文件 `tool-library.ttl`，然后把 [data.ttl](../../../examples/tool-library/data.ttl) 的内容追加到文件末尾。重复的前缀定义取值相同。
3. 在 Protégé 中通过 **File → Open** 打开合并后的文件。在 **Classes** 视图查看 Tool、PowerTool 和 StoredTool，找到 StoredTool 的等价类表达式。
4. 在 **Reasoner** 菜单选择 **HermiT**（若已安装），并启动推理机。如果你安装的版本没有 HermiT，可以选择支持本模型所用构造的 OWL 2 DL 推理机。菜单名称随版本可能略有不同。
5. 在个体视图查看电钻经推理得到的类型。也可以在 **DL Query** 输入 `StoredTool` 并查看实例。如果标签页没有显示，可以从 Window 菜单启用。若编辑器按标签显示实体，请使用界面显示的实体名。

预期电钻和梯子都会出现在 StoredTool 的实例中。PowerTool 是 Tool 的子类。由于没有公理规定每件电动工具都存放在某处，不能推出 PowerTool 是 StoredTool 的子类。

**练习。** 在临时文件中添加 `lib:ladder lib:keptAt lib:drill .`，重新打开文件并启动推理机，检查一致性。做完后删除新增的三元组。

**核对。** 新关系推出电钻是服务点，而它已经属于工具类。两个类的互斥公理使本体不一致。

[术语表与延伸阅读](reference.md) · [Primer 内容索引](coverage.md) · [Gene Ontology 的 Protégé 教程](https://github.com/geneontology/protege-tutorial)
