# 13.2　为什么两笔借用算出了四次？

[English](../../en/book/13b-weekly.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [开源项目精读](field-guide.md)

还记得[第 5 章的请求](05-design-method.md)吗？馆员想知道本周借出至少两次的实物，以及最近一次借给了谁。报表突然说 T101 借了四次，T102 也达标。值班员翻遍借用单，只找到了三张。我们从原始单据把账算一遍。

**先锁定口径**　使用[借用快照](../../../examples/loans/loans.ttl)里的独立命名空间。按 UTC 借出时刻统计，含 2026 年 6 月 1 日零点，不含 6 月 8 日零点。已归还也计数。假定每笔事件分配一个稳定的 IRI，每笔只有一件工具、一位借用人、一个借出时间。最新时刻相同则全部返回。这里的 T101 对应表里的 T-101。

**先动手**　下载[交互周报](../../../examples/loans/report.html)并用浏览器打开。先勾选“按借用单号去重”，再删掉 T101 的标签。为什么第一步救回了正确次数，第二步却把两张单都丢了？

## 图没有重复三元组，表怎么会重复？

[诊断查询](../../../examples/loans/fanout.rq)要求工具还要有标签。匹配一笔借用，再给它找所有能配对的标签。把结果逐行写在纸上。

| 实物 | 借用单 | 标签 |
| --- | --- | --- |
| T101 | L1 | drill |
| T101 | L1 | battery |
| T101 | L2 | drill |
| T101 | L2 | battery |
| T102 | L3 | saw |
| T102 | L3 | manual |

RDF 图里的同一三元组只保留一份。SPARQL 在这里数的是一组组变量绑定，每个能配对的标签都产生一行。把标签列藏起来，行数也不会自动减少。`COUNT(*)` 得到 4、2。`COUNT(DISTINCT ?loan)` 对单号去重后得到 2、1。若按借用人去重，同一人借两次又会被少算。

再试一个反例。删掉 T101 的所有标签，强制匹配标签的查询连这两笔借用都看不见。去重无法救回丢失的行。周报的入选条件里没有标签，所以先让标签退出统计。展示时若需要，可单独补充。

```mermaid
flowchart LR
    a["五张单"] -->|按周筛选| b["三张单"]
    b -->|连接标签| c["六行匹配"]
    b -->|按实物分组| d["T101 两次 · T102 一次"]
    d -->|至少两次| e["T101 与最近时刻"]
    e -->|回查单据| f["L2 · 小林"]
```

## 先算时间，再找人

读[完整周报](../../../examples/loans/weekly.rq)时，从内层查询开始。以下片段沿用文件中的前缀。

~~~sparql
SELECT ?tool (COUNT(DISTINCT ?event) AS ?count) (MAX(?time) AS ?latest)
WHERE {
  ?event a :Loan ; :tool ?tool ; :out ?time .
  FILTER (?time >= "2026-06-01T00:00:00Z"^^xsd:dateTime &&
          ?time <  "2026-06-08T00:00:00Z"^^xsd:dateTime)
}
GROUP BY ?tool
HAVING (COUNT(DISTINCT ?event) >= 2)
~~~

1. `FILTER` 逐条挑出周内事件。L0 早了一秒，L4 恰好落在下一周，均不进入分组。相邻两周共用一个边界，边界上的记录只计一次。
2. `GROUP BY` 为每件实物建组。`HAVING` 检查整组是否达标。对 T101，内层现在只剩实物、2 和周四 14:00。
3. `MAX` 保留最大时刻，没有保留所属行。`SAMPLE(?who)` 可以任取一位借用人，并不保证选到小林。外层重新用 **同一实物和同一时刻** 匹配借用单，再从该单取人。少用一个连接条件，都有机会把别人带进来。

第一次运行的核心结果如下，程序会把 UTC 的 `Z` 显示为 `+00:00`。

`T101 | 2 | 2026-06-04T14:00:00Z | L2 | Lin`。测试还会在内存中改变数据，不会改动文件。

~~~sh
python examples/loans/check.py
~~~

## 在自己的五张单上拆开跑

先从[第 6 章副本](06-rdf-to-owl.md#desk)打开 `study/loans.ttl`。这里 `:T101` 才是工具，`:L1` 是单号。`:out` 是带时区的借出时刻。上一节的 `"Mon"` 只适合显示，不能用来跨周排序。`^^xsd:dateTime` 给出数据类型，末尾的 Z 表示 UTC。

~~~sh
python examples/practice.py query study/loans.ttl examples/loans/fanout.rq
python examples/practice.py query study/loans.ttl study/weekly.rq
~~~

第一条返回 T101 的 4、2 与 T102 的 2、1，第二条只返回 T101 的 L2。要看中间结果，复制 `study/weekly.rq` 最上面的两个 PREFIX，再把本节内层 `SELECT` 到 `HAVING` 的片段接在后面，存为 `study/groups.rq`。先删掉 HAVING 整行，执行下方命令。再恢复那行重跑。组数应从 2 变成 1，留下的三列还没有借用人。

~~~sh
python examples/practice.py query study/loans.ttl study/groups.rq
~~~

想复现下文的并列题，先写预期，再把这两张单追加到 `study/loans.ttl`，重跑上面的第二条。观察哪一列在两行之间保持相同，哪一列区分了事件。做完删除这两行。`examples/loans/check.py` 另读原始快照，因此它不会显示你刚追加的单。

~~~turtle
:L5 a :Loan ; :tool :T103 ; :borrower :Jo ; :out "2026-06-04T14:00:00Z"^^xsd:dateTime .
:L6 a :Loan ; :tool :T101 ; :borrower :Jo ; :out "2026-06-04T14:00:00Z"^^xsd:dateTime .
~~~

## 轮到你审查报表

在 L2 相同时刻加一张 T103 的借用单，再给 T101 加一张与 L2 同时的借用单。T103 与 T101 同型号。只做这两项改动，最终输出几行，每行几次？如果只给整个查询加 `LIMIT 1` 会丢掉什么？

<details>
<summary>先画两组，再看答案</summary>

T103 只有一次，不达标。T101 有三次，其中两笔并列最新，所以输出两行，每行次数都是 3。合计时不能把这两行相加成 6。`LIMIT 1` 会截掉并列事件，换个有多件达标的快照，还会把别的工具整组截掉。若业务坚持只留一个人，需要业务方认可的决胜规则。

检查器还单独加入一张周一零点的单，所以它的并列场景里 T101 是四次。分清手算题和程序分别改了哪些前提。

</details>

<a name="tickets"></a>

## 合上借用周报，独立验收维修单

用[第 6 章的 `study/tickets.ttl`](06-rdf-to-owl.md#desk)。回看[纸上预测](05-design-method.md)，先自己在 `study/tickets.rq` 里回答“本周哪些实物至少开了两张单，最近的是哪张”。这里的每张单都有一件实物和一个开单时刻。与借用报表相比，哪些变量可以直接保留，哪些谓词必须换？

<details>
<summary>对照一种可运行的写法，再验证重传和改派</summary>

~~~sparql
PREFIX : <https://example.org/repairs#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?item ?count ?ticket WHERE {
  {
    SELECT ?item (COUNT(DISTINCT ?id) AS ?count) (MAX(?time) AS ?latest)
    WHERE {
      ?id :concerns ?item ; :opened ?time .
      FILTER (?time >= "2026-06-01T00:00:00Z"^^xsd:dateTime &&
              ?time <  "2026-06-08T00:00:00Z"^^xsd:dateTime)
    }
    GROUP BY ?item
    HAVING (COUNT(DISTINCT ?id) >= 2)
  }
  ?ticket :concerns ?item ; :opened ?latest .
}
ORDER BY ?item ?ticket
~~~

~~~sh
python examples/practice.py query study/tickets.ttl study/tickets.rq
~~~

先得到 S1、2、W2。把 W1 那行原样再贴一遍重跑，结果不变。再只把 W2 的 `:S1` 改为 `:S2`，应变为 S2、2、W2。若出现 M8 或 3，检查分组键。若改派后仍指向 S1，把内层的分组对象和外层的匹配对象并排核对。恢复原文件。

</details>

若源系统用两个 IRI 重发同一张单，按 IRI 去重仍会多算。先建立跨系统事件标识规则。下一节检查一张单自身必须满足哪些约定。

规范定位见 [聚合](https://www.w3.org/TR/sparql11-query/#aggregates)、[分组后筛选](https://www.w3.org/TR/sparql11-query/#having)和[子查询](https://www.w3.org/TR/sparql11-query/#subqueries)。

---

[← 上一节 · 第十三章　用 SPARQL 查询，用 SHACL 校验](13-query-validation.md) · [下一节 · 13.3　坏数据为什么通过了校验？ →](13c-contract.md)
