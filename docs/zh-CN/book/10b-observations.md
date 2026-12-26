# 10.2　从真实本体借用观测模型

[English](../../en/book/10b-observations.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [开源项目精读](field-guide.md)

维修员给 T101 的电池测了两次电压，第一次记下 18.2 V，第二次记下 17900 mV。他问电压升了还是降了。先别换算。要是第二次换了一块电池，这两个数还能说明同一块电池的变化吗？

如果在电钻上挂两个 `:voltage` 和两个 `:time`，你会得到两个数值和两个时间。无论交换哪一次的时间，三元组集合都相同。关联已经丢失，后面的查询无法还原。这和第 5 章丢掉借用单号后的困境相同。

## 从开源模型里读出可复用的部分

打开 [W3C 的手机气压计实例](https://github.com/w3c/sdw/blob/7bd73ac1f7e19a252db2f68a6c0d6f96c0094687/ssn/integrated/examples/iphone_barometer-sosa.ttl#L20-L53)。先找到手机、传感器、被观测的大气和两条观测。手机承载传感器，传感器做观测，观测描述大气的某项性质。沿着两次观测各自的边读，就能知道哪个时间对应哪个结果。

| 用一句话提问 | SOSA 提供的角色 | 在维修台上 |
| --- | --- | --- |
| 发生了哪一次测量 | `sosa:Observation` | r1 或 r2 |
| 测的是谁的性质 | `sosa:hasFeatureOfInterest` | 电池 battery9 |
| 测了什么 | `sosa:observedProperty` | 端电压 terminalVoltage |
| 谁执行测量 | `sosa:madeBySensor` | 电压表 meter |
| 产生了什么值 | `sosa:hasSimpleResult` | 18.2 或 17900 |
| 哪时得到结果 | `sosa:resultTime` | 09:00 或 10:00 UTC |

```mermaid
flowchart LR
    t["电钻 T101"] -->|装有| b["电池 9"]
    r1["观测 r1"] -->|测量对象| b
    r2["观测 r2"] -->|测量对象| b
    r1 -->|仪表| m["电压表"]
    r2 -->|仪表| m
    r1 --> x["09:00 · 18.2 V"]
    r2 --> y["10:00 · 17900 mV"]
```

在[本地数据](../../../examples/fieldwork/readings.ttl)里，`sosa:` 开头的词沿用标准定义。`:hasBattery` 和 `:unit` 由本课程定义。读者可以用任意前缀，展开后的 IRI 必须一致。这里直接引用词汇，练习无需自动下载整个本体。若打算依赖上游的推论，另行记录加载的模块、版本及其带来的公理。

## 跟着一条数值走完计算

[查询](../../../examples/fieldwork/volts.rq)先沿 T101 找到 battery9，只接收对这块电池测得的端电压。接着用一张两行的小表查换算因子。这里的单位是课程数据约定，每次观测只有一个数和一个单位。

~~~sparql
VALUES (?unit ?factor) { (:volt 1.0) (:millivolt 0.001) }
BIND (?value * ?factor AS ?volts)
~~~

第一行乘 1，仍为 18.2 V。第二行乘 0.001，得到 17.9 V。按结果时间排序，后一次比前一次低 0.3 V。这两次读数本身解释不了原因。普通数值比较会把 17900 排在 18.2 前面，类型都写成十进制也无法纠正单位差异。

~~~sh
python examples/fieldwork/check.py
~~~

看最后三项。第一项核对读数和顺序。第二项把单位改成未知值，换算表匹配不到，结果只剩 r1。第三项恢复单位，把第二次测量的对象改成另一块电池，仍只剩 r1。真实报表还要单列被丢弃的记录及原因，否则“只剩一行”可能被误读成“只测了一次”。

## 模型可以用到哪里？

- **时间**　仪表在 09:00 采样，09:05 算出结果，09:20 上传。结果时间填 09:05。现象对应的时刻或区间可用 `sosa:phenomenonTime` 连接时间实体。上传时间另记来源系统的接收记录。
- **部件变更**　本例假设两次测量期间装的是同一块电池。若电池可更换，要保存安装事件和有效期。用今天的电池清单回查上个月，会把正确的历史测量漏掉。
- **数据交换**　约定只有一个简单值时，本地单位字段够用。需要同时表达单位、不确定度和校准信息时，可以用 `sosa:hasResult` 指向有独立身份的结果，再选合适的量值词表。

**迁移题**　同一台冷柜有上下两层，探头在中午互换。要比较上层上午和下午的温度，应该沿探头还是沿被测对象分组？

<details>
<summary>先画图，再核对</summary>

给上层和下层各一个标识，每次观测都指明对应区域、温度、时间和实际探头。按上层区域筛选才能跨过换探头的时刻。按探头分组回答的是仪器的读数历史。若只保存了探头编号，必须另有带有效期的安装记录，才有证据恢复对应关系。

</details>

## 查漏，为什么日报只剩一次测量？

~~~sh
python examples/practice.py query study/readings.ttl study/volts.rq
~~~

在 `study/readings.ttl` 找 `:r2`。手算 `17900 × 0.001 = 17.9`，和 r1 的 18.2 伏比较，按结果时间晚一小时的读数低了 0.3 伏。小数尾零不影响数值。只将 r2 的 `:millivolt` 改成 `:mV`，再运行上面的命令。现在只有一行。`VALUES` 只接受两种约定的单位标识，拼写不同的单位在换算前就被过滤了。

把下面的检查另存为 `study/units.rq`。它独立列出所有测量及可选单位。运行第二条命令，应能看到 r2 及新单位。若整条单位属性缺失，对应格子显示 `—`。这样能区分“没有测量”和“测量无法转换”。先确认来源单位，再将它改回 `:millivolt`，重新检查两行。

~~~sparql
PREFIX : <https://example.org/workshop#>
PREFIX sosa: <http://www.w3.org/ns/sosa/>
SELECT ?reading ?unit WHERE {
  ?reading a sosa:Observation .
  OPTIONAL { ?reading :unit ?unit }
}
ORDER BY ?reading
~~~

~~~sh
python examples/practice.py query study/readings.ttl study/units.rq
~~~

查阅 [SOSA 观测](https://www.w3.org/TR/vocab-ssn/#SOSAObservation)、[现象时间](https://www.w3.org/TR/vocab-ssn/#SOSAphenomenonTime)和[结果时间](https://www.w3.org/TR/vocab-ssn/#SOSAresultTime)。

---

[← 上一节 · 第十章　数据类型、注释和本体版本](10-datatypes-metadata.md) · [下一节 · 第十一章　选择语义、语言子集和工具 →](11-semantics-tools.md)
