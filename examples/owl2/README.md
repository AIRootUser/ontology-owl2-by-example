# Complete OWL 2 DL example · 完整 OWL 2 DL 示例

[简体中文](#简体中文) · [English](#english)

## 简体中文

直接在 Protégé 打开 [library.ttl](library.ttl)，建议用 HermiT。它有独立的命名空间，打开这一个文件即可。先查看显式类型，再启动推理机查看分类。完整动手练习见[第十二章](../../docs/zh-CN/book/12-capstone.md)。

| 看什么 | 预期 |
| --- | --- |
| 电钻分类 | 属于 Tool 和 StoredTool |
| 只声明为 Tool 的 `unlocatedTool` | 能找到 Tool 类型，但 StoredTool 成员身份未知 |
| 由 Jo 管理的服务点与该点存放的工具 | 可推出 Jo 通过 `coversTool` 覆盖电钻 |
| 两个系统登记的电钻 | 发行方与资产编号组成的键推出相同个体 |
| `futureLoan` | 存在一件相关工具，推不出具体是哪一件 |
| `loan17` 和 `loan18` | 前者归为 ShortLoan，后者现有的 25 小时值不足以归类 |
| 将电钻的常设存放点同时指向已知不同的两站 | 本体不一致 |

若要用命令行复查，准备 JDK 17 和下方指定的 ROBOT jar。从仓库根目录运行共享命令。程序会检查 OWL 2 DL 结构和 16 项语义结果，包含正例、未知情况与故意制造的矛盾。程序不修改原始本体。

## English

Open [library.ttl](library.ttl) on its own in Protégé and choose HermiT. This example has its own namespace. Compare asserted types with inferred types after starting the reasoner. See [Chapter 12](../../docs/en/book/12-capstone.md) for the longer lab.

| What to inspect | Expected result |
| --- | --- |
| Type of the drill | In Tool and StoredTool |
| `unlocatedTool`, given only Tool membership | Tool, while membership in StoredTool remains undecided |
| Jo manages a site that stores the drill | Infer a `coversTool` edge from Jo to the drill |
| Drill IDs from the two source systems | Their composite key identifies one individual |
| `futureLoan` | A tool must exist, but the axioms do not name it |
| `loan17` and `loan18` | Loan 17 is a ShortLoan. Its 25-hour counterpart lacks enough evidence for that classification |
| Add two known distinct normal sites for the same drill | The ontology becomes inconsistent |

For command-line verification, use JDK 17 and the specified ROBOT jar. Run the shared commands from the repository root. The verifier checks OWL 2 DL conformance and 16 semantic outcomes, including positive results, unknowns, and a deliberately introduced contradiction. It leaves the source ontology untouched.

## Commands · 命令

[JDK 17](https://adoptium.net/temurin/releases/?version=17) · [ROBOT 1.9.11, robot.jar](https://github.com/ontodev/robot/releases/tag/v1.9.11)

~~~sh
java -version
java -jar /path/to/robot.jar validate-profile --profile DL --input examples/owl2/library.ttl
java -cp /path/to/robot.jar examples/owl2/CheckLibrary.java examples/owl2/library.ttl
~~~

The final `PASS` line checks the contradictory-site mutation. 最后一条 `PASS` 对应“两个不同的常设存放点”的反例。
