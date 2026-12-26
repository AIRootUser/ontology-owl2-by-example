# 第七章　建立类层级，连接事实，辨认身份

[English](../../en/book/07-core-owl.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

建议把 [library.ttl](../../../examples/owl2/library.ttl) 保持在旁边。这一阶段的 Turtle 片段使用该文件的前缀。例子里“工具”“资产”和“服务点”的区别都来自公理或断言，光看标识符不会得到任何类型信息。

<a name="p-4-2"></a>

## 子类、等价与互斥

~~~turtle
lib:Tool rdfs:subClassOf lib:Asset ;
    owl:disjointWith lib:Site .
lib:PowerTool rdfs:subClassOf lib:Tool .
lib:drill a lib:PowerTool .
~~~

沿着类型与子类关系走两次，电钻成为工具，也成为资产。从反方向走不通，资产可能是一台路由器。两个类若确实覆盖同样的成员，可用 `owl:equivalentClass` 表达双向包含。相同的显示名称不足以建立这个公理，尤其是跨机构时。

<a name="p-4-3"></a>

互斥约束是一个反例检查：电钻被声明为服务点后，公理推出它同时属于两个不允许重叠的类，这些前提无法共存。互斥公理本身不会给每个对象自动选类。某些业务允许多重类型，所以只有团队明确排除交集时才加它。

<a name="p-4-5"></a>

## 对象属性、子属性和逆属性

```mermaid
flowchart LR
    x["drill"] -->|normallyKeptAt| e["eastSite"]
    x -.->|keptAt| e
    e -.->|stores| x
```

实线表示输入。两条虚线表示推理结果。先用手盖住虚线，再根据下面两条公理补画。

~~~turtle
lib:normallyKeptAt rdfs:subPropertyOf lib:keptAt .
lib:keptAt owl:inverseOf lib:stores .
lib:drill lib:normallyKeptAt lib:eastSite .
~~~

先走子属性，推出 `lib:drill lib:keptAt lib:eastSite`。再走逆属性，推出 `lib:eastSite lib:stores lib:drill`。**子属性**保留方向，从更具体的关系推出一般关系。**逆属性**交换两端。你不能从“曾在图中写过存放于”反推它就是常设存放点。若要让两个名字表达完全一样的关系，用 `owl:equivalentProperty` 表达双向包含。数据属性也可以有子属性与等价属性。

<a name="p-4-6"></a>

## 定义域、值域会帮你补类型

为 `keptAt` 写 `rdfs:domain lib:Tool` 和 `rdfs:range lib:Site`。录入“从未分过类的对象 Q 存放于地点 P”时，推理机就能将 Q 归为工具、P 归为服务点。录错后可能只是多出一个类型。若原来已有互斥类型，才会暴露成逻辑冲突。

两条 domain 公理的语义是**同时属于两类**。如果你给“登记于”分别声明定义域 Tool 和 Loan，就要求主语既是 Tool 又是 Loan。想允许其中之一，应明确建一个并集范围或拆开属性，按你需要表达的含义选择。值域同理。提交时若要验证对象已经有正确类型，应针对数据写 SHACL，并约定是否在校验前推理。

<a name="p-4-7"></a>

## 正断言、负断言和身份

正断言包括“电钻是电动工具”“电钻放在东区”“编号是 T-101”。没有找到这样的边属于未确定。需要明确说“第 17 笔借用的工具不是扳手”，可用对象属性负断言。它只排除指定的主语、关系、宾语组合。以下是 RDF 写法，案例文件含有该条断言。

~~~turtle
[] a owl:NegativePropertyAssertion ;
    owl:sourceIndividual lib:loan17 ;
    owl:assertionProperty lib:forTool ;
    owl:targetIndividual lib:wrench .
~~~

数据属性负断言使用 `owl:targetValue`，例如明确排除某个编号。若对同一组合又写正断言，整个本体不一致。若两个名字指同一实物，`owl:sameAs` 让二者的身份统一，类型和属性事实也随之适用。若你只知道它们同型号，用对象属性连到同一个型号即可。明确两个个体不同用 `owl:differentFrom`。三个或更多状态需要两两不同，可以用 `owl:AllDifferent` 与 `owl:distinctMembers`。

<a name="p-4-8"></a>

## 字面量的写法会改变含义

`"001"` 的前导零作为资产编号的一部分。整数字面量 `1` 表达数值。数据属性的值域可以是 `xsd:string`、`xsd:integer`、`xsd:decimal` 等数据范围。它规定属性值的允许取值域，不能替代入站文本解析。显式类型字面量的写法如 `"12"^^xsd:integer`。标签的 `@zh` 属于语言标记写法。

**练习。** 如果有人给未知类型的 `lib:spare` 添加“存放于东区”，能自动推出它属于什么？如果 `lib:spare` 已被声明是服务点，又会怎样？

<details>
<summary>需要一点提示</summary>

找 `keptAt` 的定义域，再找 Tool 与 Site 之间的关系。

</details>

<details>
<summary>核对判断与理由</summary>

定义域推出它是工具，仍没有证据将它归为电动工具。已知它同时是服务点时，工具与服务点的互斥条件导致不一致。

</details>

<a name="probe"></a>

## 拿自己的文件问推理机

纸上推理可以继续做。要实际检验，从[第 6 章](06-rdf-to-owl.md#desk)建好 `study/`，安装 [JDK 17](https://adoptium.net/temurin/releases/?version=17)，从 [ROBOT 1.9.11](https://github.com/ontodev/robot/releases/tag/v1.9.11) 的 Assets 下载 `robot.jar` 放成 `study/robot.jar`。这是本书自动测试用的版本。重开终端后激活 Python 环境。分别检查 Java、编译器和下载内容。最后一行应为 `True`。若为 `False`，核对版本和文件后再运行 Java 实验。

~~~sh
java -version
javac -version
python -c "import hashlib; print(hashlib.file_digest(open('study/robot.jar','rb'),'sha256').hexdigest() == '53cd275c8e4c0dad1fc2c1c34174876795cd7d6b6926e1444adcbb0cb3c7ab26')"
~~~

第 7 至 11 章的探针只读 `study/library.ttl`，它是完整案例的副本。以下命令最后三个词分别是主语、问题、对象。`a` 问类型，`same` 问是否同一对象，其他词问对象关系。名字区分大小写，不用写 `lib:`。

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a Tool
java -cp study/robot.jar examples/Probe.java study/library.ttl loan17 forTool wrench
java -cp study/robot.jar examples/Probe.java study/library.ttl futureLoan forTool wrench
~~~

三次依次是 `YES`、`NO`、`UNKNOWN`。第二个问题有明确的否定断言，第三个问题换了一笔借用，两边都缺证明。[探针](../../../examples/Probe.java)先检查 OWL 2 DL 结构和一致性，再分别问正面和反面。`INCONSISTENT` 时先撤回冲突的改动。拼写错误会单独报错，不计作未知。遇到找不到 Java 源文件，请回到仓库根目录。若找不到 OWLAPI 包，检查 jar 的实际文件名和所在目录。

### 第一次对照推理机

打开[完整案例的核对表](../../../examples/owl2/README.md#简体中文)。先预测删除 `PowerTool` 到 `Tool` 的子类公理后，能否仍然证明电钻是工具。先只考虑本章第一个代码块，再考虑完整文件。

<details>
<summary>核对两种输入</summary>

第一个片段删去子类关系后没有别的证据。完整文件还有另一条推理路径，常设存放点推出 `keptAt`，其定义域又推出 Tool。还有一条，`loan17 forTool drill` 的值域同样推出 Tool。在副本中删掉 `lib:PowerTool a owl:Class ;` 下方的子类行，并一起删去文件末尾从 `[] a owl:Axiom` 开始的整段，它注释的正是这条公理。重跑第一条探针仍得到 YES。再删掉电钻的 `normallyKeptAt` 行和 loan17 的 `forTool` 行，结果才变成 UNKNOWN。恢复三行和注释。单看一个正确答案无法判断用了哪条路径。

</details>

[Primer §4.2](https://www.w3.org/TR/owl2-primer/#Class_Hierarchies) · [Primer §4.3](https://www.w3.org/TR/owl2-primer/#Class_Disjointness) · [Primer §4.5](https://www.w3.org/TR/owl2-primer/#Property_Hierarchies) · [Primer §4.6](https://www.w3.org/TR/owl2-primer/#Domain_and_Range_Restrictions) · [Primer §4.7](https://www.w3.org/TR/owl2-primer/#Equality_and_Inequality_of_Individuals) · [Primer §4.8](https://www.w3.org/TR/owl2-primer/#Datatypes) · [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/)

---

[← 上一节 · 6.2　同叫“电钻”，为什么不能合并？](06b-catalogs.md) · [下一节 · 第八章 · 8.1　组合条件，哪些工具符合要求？ →](08-class-expressions.md)
