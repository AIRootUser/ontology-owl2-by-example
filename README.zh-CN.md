# 从零学习本体与 OWL 2 · Ontology & OWL 2 by Example

[简体中文](README.zh-CN.md) · [English](README.md)

为什么“电钻是工具”和“电钻存放在东区”要用不同的关系？为什么图里没写存放点，推理机也不报错？为什么两个不同的资产名有时会被推出是同一件实物？这本教材从这些问题出发，用社区工具借用库讲清本体的想法，再教你用 RDF 和 OWL 2 把它写出来并验收。

## 选一个起点

| 你现在想做什么 | 从哪里开始 | 怎么知道学会了 |
| --- | --- | --- |
| 第一次接触本体 | [拿纸画两台电钻](docs/zh-CN/book/01-why-ontology.md)。前五章不用安装软件 | [换成图书馆](docs/zh-CN/book/05-design-method.md#task-05-b)，独立解释版本、单册和归还记录 |
| 已会 RDF | 先做[第 5 章过关题](docs/zh-CN/book/05-design-method.md#第一阶段过关题)，解释[一条边带来的类型](docs/zh-CN/book/07-core-owl.md#p-4-6) | 从第 7 章进入，尝试为每个推断找一个会让它失效的反例 |
| 带着问题来查 | [没写就是没有吗](docs/zh-CN/book/03-thinking-in-models.md#p-3) · [为什么两个名字合并了](docs/zh-CN/book/09-property-rules.md#p-6-3) · [为什么查不到](docs/zh-CN/book/11-semantics-tools.md#p-11) | 用[主题索引](docs/zh-CN/book/coverage.md)找出相关公理，改一个前提，预测结果 |

**学习方法**　先写预测，再点提示或答案。前五章持续修改同一张图。到第 7 章核对第一条机器推理，最后用新站点验收整套模型。

## 第一阶段 · 概念与建模方法

| 章节 | 读完能做到 |
| --- | --- |
| [1. 本体到底解决什么问题](docs/zh-CN/book/01-why-ontology.md) | 从多个系统的真实歧义出发，决定哪些对象和关系需要统一 |
| [2. 类、个体、属性和公理](docs/zh-CN/book/02-building-blocks.md) | 把“是一种”“是一个”“有关系”和“有属性值”分开 |
| [3. 用反例理解推理](docs/zh-CN/book/03-thinking-in-models.md) | 自己判断蕴涵、未知、类不可满足和本体不一致 |
| [4. 本体、知识图谱和数据库各做什么](docs/zh-CN/book/04-place-in-stack.md) | 找到 RDF、OWL、SPARQL、SHACL 和事务服务各自负责的事 |
| [5. 从问题到可验收的本体](docs/zh-CN/book/05-design-method.md) | 写能力问题、拆解借用事件、设计正例和反例 |

## 第二阶段 · RDF 与 OWL 2

| 章节 | 读完能做到 |
| --- | --- |
| [6. 把意思写成 RDF](docs/zh-CN/book/06-rdf-to-owl.md) | 读写三元组、IRI、字面量、空白节点，识别 OWL 的不同语法 |
| [7. 建立类层级、连接事实、辨认身份](docs/zh-CN/book/07-core-owl.md) | 运用子类、互斥、属性层级、定义域值域和身份断言 |
| [第八章 · 8.1　组合条件，哪些工具符合要求？](docs/zh-CN/book/08-class-expressions.md) | 用互斥证据区分否定和未知 |
| [8.2　“只在分站”和“至少有一个分站”](docs/zh-CN/book/08b-restrictions.md) | 切换四个条件，对照 16 组 HermiT 结果 |
| [8.3　一条记录能证明恰好一个吗？](docs/zh-CN/book/08c-cardinality.md) | 分别证明下界和上界，区分逻辑约束和提交规则 |
| [8.4　枚举列出了几个不同的状态？](docs/zh-CN/book/08d-enumeration.md) | 解释新名字、已有状态和矛盾的关系 |
| [9. 让属性自己参与推理](docs/zh-CN/book/09-property-rules.md) | 运用属性特征、属性链与复合键，解释何时产生相等 |
| [10. 数据类型、注释和本体版本](docs/zh-CN/book/10-datatypes-metadata.md) | 写数据范围，记录模型决策，管理声明、导入和依赖版本 |
| [11. 选择语义、语言子集和工具](docs/zh-CN/book/11-semantics-tools.md) | 区分 DL 与 Full，知道何时选择 EL、QL 或 RL |

## 第三阶段 · 从模型到验收

| 章节 | 读完能做到 |
| --- | --- |
| [12. 读懂实验输出](docs/zh-CN/book/12-capstone.md) | 先在原始数据上跑通推理、查询与校验 |
| [13. 用 SPARQL 查询，用 SHACL 校验](docs/zh-CN/book/13-query-validation.md) | 对照推理前后的结果，找出缺少编号或编号类型有误的记录 |
| [14. 用 Protégé 或命令行检查推理](docs/zh-CN/book/14-protege.md) | 选择一条操作路线，定位一组冲突的前提 |
| [15. 结课项目 · 为北区建模并验收](docs/zh-CN/book/15-north-site.md) | 交付独立模型、两次查询结果、校验与反例 |

## 实验与附录

- [第 8.2 节的交互实验](examples/owl2/restrictions.html)，在 GitHub 文件页下载原文件后，用浏览器离线打开。也可在[正文](docs/zh-CN/book/08b-restrictions.md)直接做纸上练习。

- [跑一次实验](#跑一次实验)，观察推理、查询和校验各自给出的结果。
- [完整 OWL 2 DL 案例和实测方法](examples/owl2/README.md#简体中文)，用 HermiT 验证应当推出、不应推出和已知矛盾三类情况。
- [W3C OWL 2 Primer 内容索引](docs/zh-CN/book/coverage.md)，逐项定位讲义和自测题。
- [术语表与延伸阅读](docs/zh-CN/book/reference.md) · [参与贡献](CONTRIBUTING.md)

## 跑一次实验

安装 Python 3.12 后，在仓库根目录运行：

~~~sh
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples/tool-library/run.py --check
~~~

如果系统以 `python3` 启动 Python 3.12，创建环境时用 `python3`。推理前后查询结果从 **0 条增至 2 条**。基础数据通过 SHACL 校验，加入缺少资产编号的砂光机后触发违规。最后一行应是 `All lab checks passed.`。可继续看[查询与校验](docs/zh-CN/book/13-query-validation.md)和 [Protégé 操作](docs/zh-CN/book/14-protege.md)。

## 来源与许可

教材与案例为原创，参考了 [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) 及[阅读指南](docs/zh-CN/book/reference.md)中的规范。教程文字采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，代码、可运行示例和自动化采用 [MIT 许可证](LICENSE)。第三方链接资源遵循各自的条款。
