# 第十章　数据类型、注释和本体版本

[English](../../en/book/10-datatypes-metadata.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

借用库想把“计划借用时长为 1 至 24 个完整小时”的借用归为短期借用。这个条件有三个需要明确的问题：谁提供时长、单位是否统一、边界是否包含 24。OWL 可以用已归一化的值做分类。计算借出和归还时间相差几小时，应由源系统或准备数据的管道完成。

<a name="p-7"></a>

## 值、数据范围和对个体的限制

```mermaid
flowchart LR
    h["计划时长"] --> a["12 小时"]
    h --> b["25 小时"]
    a --> c["存在区间内的值"]
    b --> d["这个值在区间外"]
    c --> e["推出短期"]
    d --> f["是否还有合格值？"]
```

数据**类型**给出一类值，例如整数。用约束面（facet）可以从类型中挑一个范围。比如 `minInclusive 1` 与 `maxInclusive 24` 同时限制整数。使用 `minExclusive` 或 `maxExclusive` 时，对应端点被排除。

~~~turtle
lib:ShortDurationHours a rdfs:Datatype ;
    owl:equivalentClass [
        a rdfs:Datatype ;
        owl:onDatatype xsd:integer ;
        owl:withRestrictions ( [ xsd:minInclusive 1 ] [ xsd:maxInclusive 24 ] )
    ] .
~~~

这段定义的成员是整数值。ShortLoan 的成员则是借用事件个体。完整案例把它声明成 `Loan and (durationHours some ShortDurationHours)`。12 小时落在数据范围内，`loan17` 归为 ShortLoan。25 小时这个值不在范围内，无法凭该条记录归类。由于 `durationHours` 暂时没有功能性约束，OWL 仍允许这一笔同时有一个未记录的合格值，所以这条 25 小时的断言本身也不能推出它一定不是 ShortLoan。

| 需求 | 对应方式 |
| --- | --- |
| 时长在区间内 | 数据类型限制，约束面必须受所选类型支持 |
| 状态编号只能取三个字面值 | 值的枚举 `DataOneOf`，区别于列举个体的 `ObjectOneOf` |
| 所有值都符合区间 | 数据属性上的 `only` 条件，仍要另行要求存在 |
| 至少有一个具体值 24 | 数据属性上的 `value` 条件 |
| 每个事件最多一个时长值 | 功能数据属性，比较的是数据值而非文本拼写 |
| 提交的小时数必填且在 1 至 24 之间 | SHACL 的存在、数据类型和边界约束，或业务表单校验 |

数据范围也能用交集、并集和补集组合。比如“允许 1 至 24 或 48 至 72”是两个数据范围的并集。确认工具支持你用到的数据类型和 facet。用范围推理前，顺便检查记录有没有把小时和分钟混填或把 `"12"` 当整数。

<a name="p-8-1"></a>

## 三种注释分别给谁看

| 注释对象 | 适合记录什么 |
| --- | --- |
| 实体 | 名称、同义词或供人判断的定义，如 Tool 的双语标签 |
| 公理 | 为什么说电动工具是工具，哪个规范或会议确认了它 |
| 本体文档 | 标题、维护者、版本描述和变更声明 |

[案例](../../../examples/owl2/library.ttl) 用 `owl:Axiom` 节点引用被注释的三元组，分别指明源、属性、目标，再记录 `sourceNote`。原来的子类三元组仍然在模型中。直接语义下，删掉来源注释不会改变子类推理；这提醒你另写清楚“把供应商字段认作电动工具”到底依赖审校政策，还是已经表达成了正式公理。

<a name="p-8-3"></a>

## 声明、标识与导入要分开

- **实体声明**说明一个 IRI 是类、命名个体、对象属性、数据属性、注释属性或数据类型。声明一个类不等于断言某个成员。把实体种类写清楚也让编辑器能按正确的语法解析。
- **本体 IRI**用来标识一套本体。**版本 IRI**标识其中一个版本。把文件从 `ontology.ttl` 改名并不等于更换本体 IRI。案例里 `owl:versionInfo "1.0"` 供人阅读，具体版本由 `owl:versionIRI` 标识。
- **前缀**是本文件的缩写。写了外部的前缀或引用了别人的 IRI，单凭这些还没有导入外部公理。
- **`owl:imports`** 才把依赖本体纳入推理范围，包含其传递导入。需要可复现时，固定依赖版本，并用本地 catalog 把版本 IRI 映射到受控文件。检查载入的闭包，防止上游升级悄悄改变推论。
- **兼容性信息**可以记录 `owl:priorVersion`、`owl:backwardCompatibleWith`、`owl:incompatibleWith`。把这些当成维护方的版本说明，实际兼容性要用下游查询与推理回归验证。

**练习。** 维护方把旧版本里互斥的 Tool 和 Site 改成允许重叠，并贴上“向后兼容”的说明。你用什么测试来审查？

<details>
<summary>需要一点提示</summary>

把同一个对象放进原先不能重叠的两个类，分别在两个版本中试一次。

</details>

<details>
<summary>核对判断与理由</summary>

在旧版里把同一个体声明为 Tool 和 Site 会造成不一致。新版可能让原来应报错的情况变成一致。用这条反例检查语义行为，并测试下游的校验和查询是否依赖这条互斥公理。

</details>

<a name="p-8-2"></a>

### 换了文件名，依赖跟着换吗？

一组人用 `tools:` 缩写词汇，另一组用 `lib:`。如果展开后的 IRI 相同，两组仍然在说同一个名字。反过来，即使文件名和前缀都不变，换掉导入版本也可能引入一条新的互斥公理。排查时记录本体 IRI、版本 IRI、实际载入的文件，再用本章的重叠反例比较结果。

## 同一条 25 小时的记录，怎样得到三种判断？

在 `study/library.ttl` 上先问一次，再逐行做下表的实验。每一次都从原版开始，运行同一命令。

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl loan18 a ShortLoan
~~~

| 对 loan18 的操作 | 回答 | 哪个条件起作用 |
| --- | --- | --- |
| 保留 25 | UNKNOWN | 还可能有第二个值 |
| 将 25 换成 24 | YES | 上端点也在区间内 |
| 保留 25，追加 `lib:loan18 lib:durationHours 1 .` | YES | 至少一个合格值即可 |
| 保留 25，只追加 `lib:durationHours a owl:FunctionalProperty .` | NO | 另一个不同的合格值已不可能 |

若后两步叠在一起，先出现的是不一致。声明功能性之前要向业务方确认“计划时长”和“实际时长”是否被误放在同一个字段里。写入 `"24"` 还会碰到另一层问题，字符串不满足属性的整数值域。换成整数 `24`，恢复文件。

[Primer §7](https://www.w3.org/TR/owl2-primer/#Advanced_Use_of_Datatypes) · [Primer §8.1](https://www.w3.org/TR/owl2-primer/#Annotating_Axioms_and_Entities) · [Primer §8.2](https://www.w3.org/TR/owl2-primer/#Ontology_Management) · [Primer §8.3](https://www.w3.org/TR/owl2-primer/#Entity_Declarations) · [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/)

---

[← 上一节 · 第九章　让属性自己参与推理](09-property-rules.md) · [下一节 · 10.2　从真实本体借用观测模型 →](10b-observations.md)
