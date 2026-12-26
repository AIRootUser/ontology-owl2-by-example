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

<a name="gui"></a>

## 路线 A · 在 Protégé 里追查一件工具为什么上榜

管理员问：“电钻的登记表上只写了电动工具，为什么它也在已存放工具的名单里？”先找到登记员填的内容，再让推理机给出名单和依据。最后亲手录错一条关系，看能否只撤掉这一条就恢复结果。全程可在桌面版完成，无需 Python 或 ROBOT。

[打开文件](#open) · [看定义和事实](#entities) · [启动推理](#reasoner) · [查实例](#query) · [制造并修复冲突](#conflict)

<a name="open"></a>

### 1　打开哪一个文件？怎样知道读全了？

1. 在 [Protégé Desktop 5.6.9 官方发布页](https://github.com/protegeproject/protege-distribution/releases/tag/protege-5.6.9)展开 **Assets**。按系统选文件名以 `-mac.zip`、`-win.zip` 或 `-linux.tar.gz` 结尾的包。解压整个目录，启动其中的 Protégé。跳过 `.asc` 签名和 Source code。首次遇到 **Automatic Update** 可选 **Not now**。
2. 把 [tool-library.ttl](../../../examples/protege/tool-library.ttl) 保存到自己的练习目录。已下载仓库就复制 `examples/protege/tool-library.ttl`。在 GitHub 单独下载时点文件页的 **Download raw file**，以免保存成网页。它已合并快速实验的[模型](../../../examples/tool-library/ontology.ttl)和[事实](../../../examples/tool-library/data.ttl)，不用逐个导入。
3. 在 **File → Open…** 选这份副本。若问 **Open in current window**，选 **No** 在新窗口打开。看标题栏里的文件名，再点 **Active ontology**。右侧 **Ontology metrics** 应有 **4 个类、2 个对象属性、1 个数据属性、3 个个体**。若还是 `untitled-ontology` 或全是 0，先切回打开文件的窗口。若只有类没有个体，检查是否只开了 `ontology.ttl`。

![Active ontology 的右栏列出 4 个类、2 个对象属性、1 个数据属性与 3 个个体](../../../examples/protege/active.png)

本节截图来自 Linux 上的 Protégé Desktop 5.6.9（跨平台包、Java 17、HermiT 1.4.3.456）。`/work` 是截图里的练习目录。macOS 版的菜单在屏幕顶部。图中的 **33** 是 OWL 公理数。同一份文件用 RDF 工具读出 **45** 条三元组，因为表达一个交集等公理会用到多条三元组。

<a name="entities"></a>

### 2　把一条定义和一张登记表放在一起看

先选 **View → Render by entity IRI short name (Id)**，让界面和后面的输入都用 `StoredTool`。标签 `Stored tool`、`已存放工具` 和短名可以指向同一个类。切换显示方式不会改它的 IRI。

点 **Entities → Classes**。左侧 **Class hierarchy** 保持 **Asserted**，逐级点小三角展开 `owl:Thing → Tool`，再点 `StoredTool` 的名字。若右侧仍写着 **Nothing Selected**，说明只展开了树，还没选中类。看右下 **Description → Equivalent To**，上面的 **Annotations** 只列名称等说明。

![在 Tool 下选中 StoredTool，右下 Equivalent To 显示交集和存在限制](../../../examples/protege/definition.png)

把 `Tool and (keptAt some Site)` 读成两个要核实的问题。它是工具吗？能否确定它通过 `keptAt` 指向至少一个服务点？`and` 要求两项都成立，`some` 允许有多个地点。**Equivalent To** 让条件可以双向使用。名单中的成员必须满足条件，满足条件的对象也会自动进入名单。若只把这一行写在 **SubClass Of**，就只承诺了前一个方向。

在 **Entities** 里切到 **Individuals**，点左边的 `drill`。留意这是个体列表，顶端另有一个 **Individuals by class** 标签页。先不要启动推理机。

![电钻的原始记录，Types 只有 PowerTool，右下可见存放地和资产编号](../../../examples/protege/before.png)

| 在哪里读 | 文件里写了什么 | 能为哪一步提供证据 |
| --- | --- | --- |
| Description → Types | `PowerTool` | 类树显示电动工具属于 `Tool` |
| Property assertions → Object property assertions | `keptAt eastSite` | 再点左边的 `eastSite`，它的类型为 `Site` |
| Data property assertions | `assetCode "T-101"` | 编号是字符串，不能拿来当地点 |

再看 `ladder`。它直接登记为 `Tool`，也指向 `eastSite`。先预测谁会入选，再点回 `drill`。两张登记表里都没有手填 `StoredTool`。

<details>
<summary>界面和截图不同，怎么找回标签页和短名称？</summary>

在 **Window → Tabs** 里只勾上缺少的 **Active ontology**、**Entities** 或 **DL Query**。已有勾的项目再点一次会隐藏。**Classes** 可以单独开，本节使用 **Entities** 内的子页。

![Window 菜单中的 Tabs 列出 Entities 和 DL Query](../../../examples/protege/tabs.png)

若带空格的标签让查询变红，从 **View** 选第一项，然后重新输入短名。名称区分大小写。

![View 菜单第一项按实体 IRI 短名称显示](../../../examples/protege/render.png)

</details>

<a name="reasoner"></a>

### 3　分两次点 Reasoner，再向推理结果要证据

1. 点 **Reasoner → HermiT 1.4.3.456**。菜单会收起。若之前选中 `None`，此时底栏才开始提示 **Start reasoner**。
2. 再打开 **Reasoner**。如图，黑点表示已经选好。点最上面的 **Start reasoner**，等底栏显示 **Reasoner active**，确认右下角 **Show Inferences** 已勾选。新窗口要单独检查状态。

![HermiT 旁已有黑点，Start reasoner 仍可点击，底栏提示启动](../../../examples/protege/hermit.png)

回到 `drill` 的 **Types**。和上图对照，原来的 `PowerTool` 下面多了一条浅黄色的 `StoredTool`。面板显示的是直接类型，`Tool` 这个更宽的类型没有单列。这里的推理结果也没有自动写回原文件。

![推理后的电钻，Types 新增 StoredTool，底栏为 Reasoner active](../../../examples/protege/after.png)

点 **StoredTool 这一行**右侧的 **?**。每个 **Explanation** 都是一组足以推出结论的前提，任选一组读完即可。顺序可能变化。

![电钻分类的两组证明，一组用站点的显式类型，另一组用 keptAt 的值域](../../../examples/protege/proof.png)

找含 `keptAt Domain Tool` 和 `keptAt Range Site` 的那组。仅从 `drill keptAt eastSite` 这条边，就能按定义域把左端归为工具，按值域把右端归为服务点。再套用等价定义，就得到 `drill` 属于 `StoredTool`。这解释了为什么某组证据里连 `PowerTool` 都没出现。**删除一种证明用到的事实，其他证明仍可能成立。** 点 **OK** 返回。

<a name="query"></a>

### 4　为什么查到了红色的 owl:Nothing？

点顶端 **DL Query**，在右上 **Query (class expression)** 的大框输入 `StoredTool`。此处写类表达式，省略 `lib:` 和句号。先只勾右侧 **Query for → Subclasses**，保留 **Display owl:Nothing**，点 **Execute**。旁边的 **Add to ontology** 会编辑本体，本次用不到。

![只查 Subclasses 时结果为 owl:Nothing，右侧 Instances 未选](../../../examples/protege/subclasses.png)

这里问的是“哪些类一定包含在已存放工具类里”。空类 `owl:Nothing` 是任何类的子类。另一个看似合理的答案 `PowerTool` 没有出现。想象一台刚购入、确实还没有存放点的电动工具，它仍符合这份模型。电钻这个个体入选，无法保证所有电动工具都入选。

**保持输入不变**，取消 **Subclasses**，勾 **Instances**，清空 **Name contains**，再点 **Execute**。看结果标题 **Instances (2 of 2)**，应有 `drill` 和 `ladder`。这是在问哪些具名个体满足条件。

![同样查询 StoredTool，改查 Instances 后得到 drill 和 ladder](../../../examples/protege/instances.png)

再做两次对照，每次都替换整个输入框，点 **Execute**。

| 输入 | 预期实例 | 试着解释 |
| --- | --- | --- |
| `Tool and (keptAt some Site)` | `drill`、`ladder` | 展开等价定义，名单不变 |
| `PowerTool` | 只有 `drill` | 没有足够证据把梯子归为电动工具。也不能据此断言它一定不是电动工具 |

> 输入框红框、按钮变灰时，下面可能仍显示**上次**的名单。先检查短名、大小写和括号，确认输入框中只有一个表达式。若菜单显示 **None**，回到[启动推理](#reasoner)。如果和第 11 章的结果数对不上，先查标题栏，完整版 `library.ttl` 用的是另一套数据。

<a name="conflict"></a>

### 5　只录错一条关系，找出谁同时成了工具和服务点

保留正常文件，下面在练习副本中操作，不用保存。回到 **Entities → Individuals**，点 `ladder`。保留原来的 `keptAt eastSite`。在右下 **Object property assertions** 标题旁点 **+**。弹窗标题是主语 `ladder`。左框填 `keptAt`，右框填 `drill`，确认后点 **OK**。别点到 **Types**、**Data property assertions** 或带 **Negative** 的区域。

![在 ladder 的对象属性断言弹窗中左填 keptAt，右填 drill](../../../examples/protege/edit.png)

此时梯子有两条关系。底栏提示 **Reasoner state out of sync with active ontology**，说明结果还停在修改前。点 **Reasoner → Synchronize reasoner**。如果在外部编辑器改了文件，须先让 Protégé 重新读取磁盘文件，再启动推理。同步只对当前窗口已加载的内容生效。

![右侧保留原关系并增加 keptAt drill，菜单中可用 Synchronize reasoner](../../../examples/protege/sync.png)

看到 **Help for inconsistent ontologies** 就达到了实验目的。暂停读查询结果，点 **Explain**。已关掉弹窗可用 **Reasoner → Explain inconsistent ontology**。

![不一致提示框下方有 Explain 和 Cancel](../../../examples/protege/warning.png)

**先猜一次。** 冲突来自梯子有两个存放点，还是来自其中一个存放点的身份？

<details>
<summary>沿着 Explain 的每一行还原冲突</summary>

![多组冲突证据都包含 ladder keptAt drill、keptAt Range Site 和工具与站点互斥](../../../examples/protege/conflict.png)

1. `ladder keptAt drill` 让电钻站在箭头右端。`keptAt Range Site` 推出电钻是 `Site`。
2. 原有的 `drill keptAt eastSite` 让电钻站在另一条箭头左端。`keptAt Domain Tool` 推出电钻是 `Tool`。另一组解释用资产编号及其定义域，也能推出同一件事。
3. `Site DisjointWith Tool` 禁止同一个对象同时属于这两类。这份模型允许多个 `keptAt` 值。即使删掉梯子的 `keptAt eastSite`，上面各条前提依然成立。

每组都指向同一条新录入的关系。回看登记单，错误是把设备当成了存放地点。保留互斥约定，只修这一笔。规范依据见 [OWL 2 直接语义的表 4–6](https://www.w3.org/TR/owl2-direct-semantics/)。

</details>

### 6　恢复后重新验收

关闭解释框。若刚才只添加了这一条，点一次 **Edit → Undo**。确认 `ladder` 只剩 `keptAt eastSite`，再次执行 **Reasoner → Synchronize reasoner**。底栏恢复 **Reasoner active**，梯子的 `StoredTool` 回来了。最后回到 **DL Query**，重输 `StoredTool`，查 **Instances** 并点 **Execute**，确认两件工具都在。

![撤销并同步后，梯子只指向 eastSite，推理类型恢复为 StoredTool](../../../examples/protege/fixed.png)

**需要从中间重来？** [conflict.ttl](../../../examples/protege/conflict.ttl) 是已录错的快照。单独打开并启动 HermiT 就能复现弹窗。它和正常文件有相同的本体 IRI，核对标题栏里的文件名。快照中的错误已经在磁盘上，不能用 **Undo** 撤回。复位时重新打开干净的 `tool-library.ttl`。

继续用同一套操作检查[工作台为什么不可能有实例](11b-repair.md#gui-repair)，或[北区负责人为什么会覆盖一把电锯](15-north-site.md#gui-north)。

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
