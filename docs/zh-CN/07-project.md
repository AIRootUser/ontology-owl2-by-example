# 7. 扩展工具借用库

[English](../en/07-project.md) · [目录](../../README.zh-CN.md)

西区服务点收到一把扳手。扩展后的模型应该能回答两个问题。西区服务点存放了哪些工具？哪些工具记录符合资产编号要求？

1. 复制示例目录后再操作。把 `westSite` 建成服务点，把 `wrench` 建成工具，录入存放关系，并指定资产编号 T-201。
2. 在副本的 `find-tools.rq` 里把 `lib:eastSite` 改为 `lib:westSite`。运行副本中的 `run.py` 时去掉 `--check`，因为验证模式使用的是原始案例的预期答案。
3. 删除扳手的资产编号并重新运行。分别查看基础数据的 SHACL 结果，以及加入故意缺少编号的砂光机后的结果。恢复扳手的编号后，基础数据应重新通过校验。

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

**延伸练习。** 增加一个问题，询问某件工具何时被借出、由谁借出、是否已归还。尝试把「借用记录」建成类，一条记录有指向工具的关系、指向借用者的关系和日期。这样同一件工具的两次借用可以拥有不同日期。写出一条样例记录和一个查询，在归还日期存在时返回它。

[术语表与延伸阅读](reference.md) · [目录](../../README.zh-CN.md)
