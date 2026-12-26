# 第十四章　观察推理结果，定位矛盾

[English](../../en/book/14-protege.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

## 两条操作路线

有图形界面时用路线 A。偏好命令行时直接看[路线 B](#cli)。两条路线用独立数据集，都能观察分类与逻辑冲突。图上半段是分类，下半段是路线 A 的负例。

```mermaid
flowchart LR
    d["电钻是工具"] --> a["满足两个条件"]
    s["存放于某服务点"] --> a
    a --> i["已存放工具"]
    b["把电钻当成存放点"] --> c["值域推出电钻是服务点"]
    d --> e["互斥冲突"]
    c --> e
```

## 路线 A · 用 Protégé 打开快速实验

1. 下载适合你操作系统的 [Protégé Desktop](https://github.com/protegeproject/protege/releases)。
2. 用文本编辑器复制 [ontology.ttl](../../../examples/tool-library/ontology.ttl)，另存为临时文件 `tool-library.ttl`，然后把 [data.ttl](../../../examples/tool-library/data.ttl) 的内容追加到文件末尾。重复的前缀定义取值相同。
3. 在 Protégé 中通过 **File → Open** 打开合并后的文件。在 **Classes** 视图查看 Tool、PowerTool 和 StoredTool，找到 StoredTool 的等价类表达式。
4. 在 **Reasoner** 菜单选择 **HermiT**（若已安装），并启动推理机。如果你安装的版本没有 HermiT，可以选择支持本模型所用构造的 OWL 2 DL 推理机。菜单名称随版本可能略有不同。
5. 在个体视图查看电钻经推理得到的类型。也可以在 **DL Query** 输入 `StoredTool` 并查看实例。如果标签页没有显示，可以从 Window 菜单启用。若编辑器按标签显示实体，请使用界面显示的实体名。

预期电钻和梯子都会出现在 StoredTool 的实例中。PowerTool 是 Tool 的子类。由于没有公理规定每件电动工具都存放在某处，不能推出 PowerTool 是 StoredTool 的子类。

**练习。** 在临时文件中添加 `lib:ladder lib:keptAt lib:drill .`，重新打开文件并启动推理机，检查一致性。做完后删除新增的三元组。

<details>
<summary>需要一点提示</summary>

沿新增的边走到宾语，再查 `keptAt` 的值域。

</details>

<details>
<summary>核对判断与理由</summary>

新关系推出电钻是服务点，而它已经属于工具类。两个类的互斥公理使本体不一致。

</details>

<a name="cli"></a>

## 路线 B · 用命令行检查完整案例

按[安装与命令](../../../examples/owl2/README.md#简体中文)准备 JDK 17 与 ROBOT，运行 `CheckLibrary.java`。脚本先检查 DL 结构，再在内存中建立单独的冲突副本。请找出 `Classified by a definition` 和 `Two known distinct sites` 两行。

### 先隔离导致冲突的证据

沿用[第 7 章的 JDK 与 jar](07-core-owl.md#probe)。第一行读取仓库原版，第二行读自己的副本。第一行最后的 PASS 代表程序在内存里成功复现反例。第二行在干净副本上应为 YES。

~~~sh
java -cp study/robot.jar examples/owl2/CheckLibrary.java examples/owl2/library.ttl
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a StoredTool
~~~

1. 在 `study/library.ttl` 末尾追加 `lib:drill lib:normallyKeptAt lib:westSite .`，只重跑第二行，先看到 INCONSISTENT。这时不要把旧的类型结果当成本次输出。
2. 保留新增事实，只把这一行的 `normallyKeptAt` 换成上位属性 `keptAt`，重跑恢复 YES。一般存放关系允许多处，常设关系才有上限。两个站点一直都在，改变的是关系的含义。
3. 撤掉新增行，再跑第二行。写下最小冲突所需的条件，包含两条常设事实、功能性，以及“两个站点不能相同”的证据。第 9 章还有一条经由相邻关系证明不同的路径。

走路线 A 也用这个办法。先恢复临时文件重开并启动推理机，再单独加回那条错边。若界面看不到新结果，确认打开的是修改后的文件、推理机已重新计算，并区分手填的类型和推理类型。

<a name="task-14-b"></a>

**试一试 · 14-B**　为什么给电钻加第二个常设存放点会冲突？删去地点不同的条件，单凭两条关系和功能性还会冲突吗？

<details>
<summary>需要一点提示</summary>

功能属性限制的是不同对象的个数。

</details>

<details>
<summary>核对判断与理由</summary>

功能性要求两个地点相同，案例明确声明二者不同。若只看功能性和两条边，两个名字可以指向同一地点。路线 A 则是工具和服务点互斥，两种冲突需要改动的事实不同。

</details>

[Gene Ontology 的 Protégé 教程](https://github.com/geneontology/protege-tutorial)

---

[← 上一节 · 13.3　坏数据为什么通过了校验？](13c-contract.md) · [下一节 · 14.2　一次改动会让哪些答案失效？ →](14b-regression.md)
