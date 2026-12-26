# 第十三章　用 SPARQL 查询，用 SHACL 校验

[English](../../en/book/13-query-validation.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

回到原始的[快速实验目录](../../../examples/tool-library)，按照[安装命令](../../../README.zh-CN.md#跑一次实验)运行实验。打开 [find-tools.rq](../../../examples/tool-library/find-tools.rq)，看看查询是怎样从东区服务点找到工具和资产编号的。

```mermaid
flowchart LR
    a["东区"] -->|存放着| b["同一件工具"]
    b -->|属于| c["StoredTool"]
    b -->|编号| d["查询要返回的值"]
```

~~~sparql
PREFIX lib: <https://example.org/tool-library#>

SELECT ?tool ?code WHERE {
    lib:eastSite lib:stores ?tool .
    ?tool a lib:StoredTool ;
          lib:assetCode ?code .
}
ORDER BY ?code
~~~

先读 `WHERE` 里的三个条件。东区存放着某件工具，这件工具属于 `StoredTool`，它还有一个资产编号。三个条件共用 `?tool`，因此必须由同一件工具满足。设想把下文练习中的扳手存放在目标站点，删掉编号后，前两个条件仍然成立，最后一个条件却找不到可填入 `?code` 的值。整行结果就消失了。

推理前，图里记的是工具「存放在」东区服务点。查询匹配的是反向的 `stores`，并要求对象属于 `StoredTool`。RDFLib 的普通查询最初匹配不到。规则引擎补充这两类事实后，SPARQL 才返回 T-101 和 T-102。其他 SPARQL 环境可能采用不同的蕴涵设置。

[shapes.ttl](../../../examples/tool-library/shapes.ttl) 以工具类为校验目标，要求每个成员恰好有一个字符串资产编号。校验使用一张未做 OWL 规则扩展的新图。由于加载了本体词汇，SHACL 可以沿着已声明的子类关系，把电动工具纳入校验范围。砂光机虽然只声明为电动工具，依然会触发违规。

~~~text
SPARQL before inference: 0 rows
SPARQL after inference: 2 rows
  lib:drill T-101
  lib:ladder T-102
SHACL base data conforms: True
SHACL base + missing-code record conforms: False
  lib:sander missing required value at lib:assetCode
All lab checks passed.
~~~

## 从一个变量写起

这一章都改[第 12 章](12-capstone.md)的 `study/west/` 副本。先别开推理。把这段保存为 `study/east.rq`，用第二个代码块第一行直接查事实。第二行留给后面的改动，每次改完 `study/west/find-tools.rq` 或数据都用它。

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT ?tool ?code WHERE {
  ?tool lib:keptAt lib:eastSite .
  ?tool lib:assetCode ?code .
}
ORDER BY ?code
~~~

~~~sh
python examples/practice.py query study/west/data.ttl study/east.rq
python study/west/run.py
~~~

`PREFIX` 展开名字，`WHERE` 里的点结束一项匹配。先用第一条填 `?tool`，有 drill、ladder 两种填法。第二条只能拿同一件的编号，剩两行。`SELECT` 取列，`ORDER BY` 排序。试把第二条的 `?tool` 单独改成 `?other`，重跑第一条命令。两件工具各能搭配两个编号，变四行，其中两行把别人的编号贴到了自己身上。把变量改回去。第 11 章出现过两个名字指向一件实物，这里是两个独立变量产生了错配。两种错误都不能只靠删重复行解决。

**练习。** 暂时把查询改成数据中记录的方向，并删去 `StoredTool` 类型模式。运行脚本时去掉 `--check`，做完后还原查询。推理前能看到几条记录？

<details>
<summary>需要一点提示</summary>

直接读 data.ttl，逐条用工具自身的地点和编号填变量。

</details>

<details>
<summary>核对判断与理由</summary>

使用 `?tool lib:keptAt lib:eastSite ; lib:assetCode ?code .` 时，推理前就能看到两条。还可以在 `study/west/data-invalid.ttl` 末尾另起一行加 `lib:sander lib:assetCode 103 .`，运行副本，随后删掉这行。值虽然存在，但 Turtle 会把它当作整数，因此 SHACL 报告图会出现数据类型违规。

</details>

## 热身练习 · 西区的扳手为什么从查询结果里消失了？

西区服务点收到一把扳手。扩展后的模型应该能回答两个问题。西区服务点存放了哪些工具？哪些工具记录符合资产编号要求？

1. 在 `study/west/data.ttl` 里操作。把 `westSite` 建成服务点，把 `wrench` 建成工具，录入存放关系，并指定资产编号 T-201。
2. 在副本的 `find-tools.rq` 里把 `lib:eastSite` 改为 `lib:westSite`。运行副本中的 `run.py` 时去掉 `--check`，因为验证模式使用的是原始案例的预期答案。
3. 把扳手记录中 `lib:westSite` 后的分号改成句号，再删掉编号那一行并重新运行。分别查看基础数据的 SHACL 结果，以及加入故意缺少编号的砂光机后的结果。恢复扳手的编号后，基础数据应重新通过校验。

<details>
<summary>参考答案</summary>

在副本的 `data.ttl` 中追加以下内容。

~~~turtle
lib:westSite a owl:NamedIndividual, lib:Site .
lib:wrench a owl:NamedIndividual, lib:Tool ;
    lib:keptAt lib:westSite ;
    lib:assetCode "T-201" .
~~~

切换到西区服务点的查询后，推理前有零条，推理后有一条，为 `lib:wrench T-201`。基础数据校验通过。去掉扳手的编号会使基础数据校验失败，查询也不再返回扳手，因为查询要求编号存在。反向关系和推断出来的类型仍然成立。

</details>

**延伸练习。** 同一把扳手被借过两次。谁借走了它，哪天借的，是否有归还日期？试着按[第五章的借用事件模型](05-design-method.md)，为每次借用写一条独立记录，分别关联工具、借用者和日期。再写一条查询，用 `OPTIONAL` 匹配归还日期，保留缺少日期的记录。

<details>
<summary>延伸题的一种写法</summary>

在副本中沿用 `lib:`，加入这两条记录。

~~~turtle
lib:l1 lib:item lib:wrench ; lib:borrower lib:jo ; lib:out "Mon" ; lib:back "Tue" .
lib:l2 lib:item lib:wrench ; lib:borrower lib:lin ; lib:out "Thu" .
~~~

在 `study/west/data.ttl` 追加上面两行。把下面的查询保存为 `study/back.rq`。它返回四列，独立运行，保留原来两列的 `find-tools.rq`。

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT ?loan ?who ?out ?back WHERE {
    ?loan lib:item lib:wrench ; lib:borrower ?who ; lib:out ?out .
    OPTIONAL { ?loan lib:back ?back }
}
ORDER BY ?loan
~~~

~~~sh
python examples/practice.py query study/west/data.ttl study/back.rq
~~~

观察 `l2` 那行的 `—`。试把 `OPTIONAL { ?loan lib:back ?back }` 换成 `?loan lib:back ?back .`，保存并重跑。

两行都有借出时间，第二行的归还时间没有绑定。去掉 OPTIONAL 的外层结构并把归还关系改成必选后，只剩第一行。未绑定也可能因为资料延迟。

</details>

[W3C SPARQL 查询语言](https://www.w3.org/TR/sparql11-query/) · [W3C SHACL](https://www.w3.org/TR/shacl/)

---

[← 上一节 · 第十二章　先跑一遍，认识三种实验结果](12-capstone.md) · [下一节 · 13.2　为什么两笔借用算出了四次？ →](13b-weekly.md)
