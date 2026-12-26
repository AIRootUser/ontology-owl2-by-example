# 从零学习本体与 OWL 2 · Ontology & OWL 2 by Example

[简体中文](README.zh-CN.md) · [English](README.md)

为什么“电钻是工具”和“电钻存放在东区”要用不同的关系？为什么图里没写存放点，推理机也不报错？为什么两个不同的资产名有时会被推出是同一件实物？这本教材从这些问题出发，用社区工具借用库讲清本体的想法，再教你用 RDF 和 OWL 2 把它写出来并验收。

## 四个阶段，各交一份作品

| 你从哪里开始 | 要做成什么 | 怎样过关 |
| --- | --- | --- |
| **一 · 零基础**　[从两把电钻开始](docs/zh-CN/book/01-why-ontology.md) | 用纸笔画出物品、型号和每一次借用 | [把电钻换成图书](docs/zh-CN/book/05-design-method.md#第一阶段过关题)，说明缺记录时为什么不能断定能借 |
| **二 · 能读懂图**　[从 RDF 到 OWL 2](docs/zh-CN/book/06-rdf-to-owl.md) | 给目录对齐词义，复用观测模型，再修复一份错误本体 | [模型修复题](docs/zh-CN/book/11b-repair.md)，解释四项失败，保住七条业务约定 |
| **三 · 能解释推理**　[从一份数据开始](docs/zh-CN/book/12-capstone.md) | [独立交付周报和校验规则](docs/zh-CN/book/14b-regression.md)，追查误计数与漏检 | [接入北区](docs/zh-CN/book/15-north-site.md)，交付模型、查询、校验结果和反例 |
| **四 · 企业项目**　[从一张备件订单开始](docs/zh-CN/book/16-business.md) | 用 ERP、CRM、商品目录和 WMS 建图，让 [AI Agent](docs/zh-CN/book/20-agent.md) 提出可核查的备货方案 | [接入新供应商](docs/zh-CN/book/22-acceptance.md)，验证放行、预留冲突和回滚 |

**免安装实验**　[离线周报实验](examples/loans/report.html) · [只在分站和至少一个分站](examples/owl2/restrictions.html)。在 GitHub 文件页点 **Download raw file**，用浏览器打开下载的 HTML 文件即可。

**跟着开源项目学**　[七个项目精读](docs/zh-CN/book/field-guide.md)从 W3C 的真实观测记录读到 ROBOT 的构建检查。每站都能用本书数据验证一个判断。

**带着问题查**　[没写就是没有吗](docs/zh-CN/book/03-thinking-in-models.md#p-3) · [为什么两个名字合并了](docs/zh-CN/book/09-property-rules.md#p-6-3) · [两笔借用怎么变成四次](docs/zh-CN/book/13b-weekly.md) · [Primer 主题索引](docs/zh-CN/book/coverage.md)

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
| [6.1　把意思写成 RDF](docs/zh-CN/book/06-rdf-to-owl.md) | 读写三元组、IRI、字面量、空白节点，识别 OWL 的不同语法 |
| [6.2　同叫“电钻”，为什么不能合并？](docs/zh-CN/book/06b-catalogs.md) | 用 SKOS 连接目录，保留词、类和实物各自的身份 |
| [7. 建立类层级、连接事实、辨认身份](docs/zh-CN/book/07-core-owl.md) | 运用子类、互斥、属性层级、定义域值域和身份断言 |
| [第八章 · 8.1　组合条件，哪些工具符合要求？](docs/zh-CN/book/08-class-expressions.md) | 用互斥证据区分否定和未知 |
| [8.2　“只在分站”和“至少有一个分站”](docs/zh-CN/book/08b-restrictions.md) | 切换四个条件，对照 16 组 HermiT 结果 |
| [8.3　一条记录能证明恰好一个吗？](docs/zh-CN/book/08c-cardinality.md) | 分别证明下界和上界，区分逻辑约束和提交规则 |
| [8.4　枚举列出了几个不同的状态？](docs/zh-CN/book/08d-enumeration.md) | 解释新名字、已有状态和矛盾的关系 |
| [9. 让属性自己参与推理](docs/zh-CN/book/09-property-rules.md) | 运用属性特征、属性链与复合键，解释何时产生相等 |
| [10.1　数据类型、注释和本体版本](docs/zh-CN/book/10-datatypes-metadata.md) | 写数据范围，记录模型决策，管理声明、导入和依赖版本 |
| [10.2　从真实本体借用观测模型](docs/zh-CN/book/10b-observations.md) | 读懂 SOSA，用两次电池测量验证对象、单位和时间 |
| [11. 选择语义、语言子集和工具](docs/zh-CN/book/11-semantics-tools.md) | 区分 DL 与 Full，知道何时选择 EL、QL 或 RL |
| [第二阶段过关　修好一份能打开的错误本体](docs/zh-CN/book/11b-repair.md) | 用 HermiT 分开检查一致性、可满足性和两个方向的蕴涵 |

## 第三阶段 · 从模型到验收

| 章节 | 读完能做到 |
| --- | --- |
| [12. 读懂实验输出](docs/zh-CN/book/12-capstone.md) | 先在原始数据上跑通推理、查询与校验 |
| [13.1　用 SPARQL 查询，用 SHACL 校验](docs/zh-CN/book/13-query-validation.md) | 对照推理前后的结果，找出缺少编号或编号类型有误的记录 |
| [13.2　为什么两笔借用算出了四次？](docs/zh-CN/book/13b-weekly.md) | 按事件计数，保留最后一笔借用和并列结果 |
| [13.3　坏数据为什么通过了校验？](docs/zh-CN/book/13c-contract.md) | 查出漏检对象，读懂报告里的节点、路径和约束 |
| [14.1　用 Protégé 或命令行检查推理](docs/zh-CN/book/14-protege.md) | 选择一条操作路线，定位一组冲突的前提 |
| [14.2　一次改动会让哪些答案失效？](docs/zh-CN/book/14b-regression.md) | 独立写查询和形状，用两次故障实验检验验收条件 |
| [15. 结课项目 · 为北区建模并验收](docs/zh-CN/book/15-north-site.md) | 交付独立模型、两次查询结果、校验与反例 |

## 第四阶段 · 企业本体、业务数据与 AI Agent

客户要 8 件滤芯。东仓有 21 件空闲，为什么只能建议先备 6 件？用同一张订单串起从建模到审批的全过程。[运行手册](examples/fulfillment/README.md#简体中文)提供离线和本地大模型两条路线，数据来自合成快照。

| 章节 | 读完能做到 |
| --- | --- |
| [16. 一张订单，四种口径](docs/zh-CN/book/16-business.md) | 把“能发几件”拆成有负责人、时间点和验收条件的业务问题 |
| [17. 企业本体的边界、身份和公理](docs/zh-CN/book/17-design.md) | 区分实物、SKU、规格、批次余额和合同，画出证据路径 |
| [18. 从四份业务导出到可追溯的图](docs/zh-CN/book/18-integration.md) | 对齐复合键、单位与快照，追查一条事实来自哪一行 |
| [19. 为什么有 21 件却只能先发 6 件](docs/zh-CN/book/19-decision.md) | 用 SHACL、OWL 和 SPARQL 逐批查证，用合同规则算出建议 |
| [20. 让 AI Agent 调用有边界的业务工具](docs/zh-CN/book/20-agent.md) | 用中英文问题驱动本地模型，检查每一次工具调用 |
| [21. 从待审批草案到库存预留](docs/zh-CN/book/21-approval.md) | 重现竞争、事务回滚和重复请求，分清谁能写入 |
| [22. 第四阶段项目 · 接入一个新供应商](docs/zh-CN/book/22-acceptance.md) | 自行扩展映射并验收业务答案、权限、证据和回退 |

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

### 继续练习

沿用同一个 Python 环境，依次跑目录与电池、周报与校验，再看备件订单在审批时遇到库存变化会怎样。

~~~sh
python examples/fieldwork/check.py
python examples/loans/check.py
python examples/fulfillment/run.py --draft --simulate race
python examples/fulfillment/test_lab.py
~~~

[第二阶段修复题](docs/zh-CN/book/11b-repair.md)可先用纸笔作答。用机器核对时另需 JDK 17 和 ROBOT。[第三阶段作业](docs/zh-CN/book/14b-regression.md)可以传入自己的查询和形状，无需修改参考答案。

## 来源与许可

教材与案例为原创，参考了 [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) 及[阅读指南](docs/zh-CN/book/reference.md)中的规范。教程文字采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，代码、可运行示例和自动化采用 [MIT 许可证](LICENSE)。第三方链接资源遵循各自的条款。
