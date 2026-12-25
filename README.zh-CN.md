# 从零学习本体与 OWL 2 · Ontology & OWL 2 by Example

[简体中文](README.zh-CN.md) · [English](README.md)

从一个社区工具借用库出发，学习如何建模、推出未显式录入的事实、用 SPARQL 查询结果，再用 SHACL 校验记录。中英文逐章对应，共用同一套文件和练习。

**零基础可以直接开始。** 阅读和编辑 Turtle 只需要文本编辑器。命令行实验使用 Python 3.12，另有一章带你在 Protégé 中操作。

| 章节 | 动手目标 |
| --- | --- |
| [1. 本体要建什么](docs/zh-CN/01-ontology.md) | 把借用库要回答的问题变成建模决策 |
| [2. 读写 RDF](docs/zh-CN/02-rdf.md) | 用 Turtle 写出三元组并添加双语标签 |
| [3. 搭建第一个 OWL 2 模型](docs/zh-CN/03-owl.md) | 定义类和属性，推断工具所属的类 |
| [4. 在信息不完整时推理](docs/zh-CN/04-reasoning.md) | 预测推论、识别不一致、选择语言子集 |
| [5. 查询与校验](docs/zh-CN/05-query-validation.md) | 对比推理前后的 SPARQL 结果，定位 SHACL 违规 |
| [6. 在 Protégé 中操作](docs/zh-CN/06-protege.md) | 看懂类层级并对本地本体进行分类 |
| [7. 扩展工具借用库](docs/zh-CN/07-project.md) | 增加服务点、编写查询、核对答案 |

[术语表与延伸阅读](docs/zh-CN/reference.md) · [参与贡献](CONTRIBUTING.md)

## 跑一次实验

安装 Python 3.12 后，在仓库根目录运行：

```sh
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples/tool-library/run.py --check
```

如果系统以 `python3` 启动 Python 3.12，创建环境时用 `python3`。推理前后查询结果从 **0 条增至 2 条**。基础数据通过 SHACL 校验，加入缺少资产编号的砂光机后触发违规。最后一行应是 `All lab checks passed.`。

## 来源与许可

教程和示例为原创，参考了 [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) 及[阅读指南](docs/zh-CN/reference.md)中的规范。教程文字采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，代码、可运行示例和自动化采用 [MIT 许可证](LICENSE)。第三方链接资源遵循各自的条款。
