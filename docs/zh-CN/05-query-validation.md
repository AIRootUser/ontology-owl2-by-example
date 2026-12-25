# 5. 查询与校验

[English](../en/05-query-validation.md) · [目录](../../README.zh-CN.md)

按照[安装命令](../../README.zh-CN.md#跑一次实验)运行实验。[find-tools.rq](../../examples/tool-library/find-tools.rq) 查询东区服务点存放的工具及资产编号。SPARQL 用 `?tool` 把几个三元组模式连接起来。

推理前，图里记的是工具「存放在」东区服务点。查询匹配的是反向的 `stores`，并要求对象属于 `StoredTool`。RDFLib 的普通查询最初匹配不到。规则引擎补充这两类事实后，SPARQL 才返回 T-101 和 T-102。其他 SPARQL 环境可能采用不同的蕴涵设置。

[shapes.ttl](../../examples/tool-library/shapes.ttl) 以工具类为校验目标，要求每个成员恰好有一个字符串资产编号。校验使用一张未做 OWL 规则扩展的新图。由于加载了本体词汇，SHACL 可以沿着已声明的子类关系，把电动工具纳入校验范围。砂光机虽然只声明为电动工具，依然会触发违规。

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

**练习。** 暂时把查询改成数据中记录的方向，并删去 `StoredTool` 类型模式。运行脚本时去掉 `--check`，做完后还原查询。推理前能看到几条记录？

**核对。** 使用 `?tool lib:keptAt lib:eastSite ; lib:assetCode ?code .` 时，推理前就能看到两条。还可以给砂光机补上 `lib:assetCode 103` 继续做校验练习。值虽然存在，但 Turtle 会把它当作整数，因此 SHACL 报告图会出现数据类型违规。

[下一章 · 在 Protégé 中操作](06-protege.md) · [W3C SPARQL 查询语言](https://www.w3.org/TR/sparql11-query/) · [W3C SHACL](https://www.w3.org/TR/shacl/)
