# 第十二章　先跑一遍，认识三种实验结果

[English](../../en/book/12-capstone.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

想直接做北区项目？[结课任务在第十五章](15-north-site.md)。第一次操作请从这里开始。你只需要把原始输入、推理后的图和校验报告区分开。暂时不用写查询，也不用安装 Protégé。

## 在运行之前先猜一次

翻开 [data.ttl](../../../examples/tool-library/data.ttl)。东区的电钻和梯子都有编号，文件只写了工具“存放于”东区。有人反过来查“东区存放着哪些已存放工具”，还要看到每件工具的编号。你认为会找到几行？如果加入一台缺编号的砂光机，谁会指出缺项？

```mermaid
flowchart LR
    a["原始图"] -->|直接匹配| b["原始查询"]
    a -->|补逆关系和类型| c["推理后的图"]
    c -->|同一条查询| d["再次匹配"]
    a -->|新副本与形状| e["校验报告"]
    f["缺编号的砂光机"] -->|只加入负例副本| e
```

## 不改文件，建立对照

先按[环境准备](../../../README.zh-CN.md#跑一次实验)创建 Python 环境。在仓库根目录运行以下命令。把三种输出分栏记录。

~~~sh
python examples/tool-library/run.py --check
~~~

<a name="task-12-a"></a>

**试一试 · 12-A**　两次查询为什么不一样？最后一次校验失败为什么仍能通过实验？

<details>
<summary>需要一点提示</summary>

两次用的是同一条查询。注意砂光机只出现在故意出错的副本里。

</details>

<details>
<summary>核对判断与理由</summary>

第一次 0 行，输入里还没有反向关系和所需类型。推理后 2 行，分别是电钻 T-101 与梯子 T-102。第三栏看 SHACL，原始提交通过，加入砂光机的副本因缺少 `assetCode` 失败。脚本要求负例确实被抓住，所以最后输出 `All lab checks passed.`。

</details>

## 从一行答案倒查四个文件

回到仓库根目录，运行下面两行。第一行可以重复执行，已有的修改会保留。若以前改过 `study/west`，先将它改名备份。第二行与原版相同才开始下一章。

~~~sh
python examples/practice.py init
python study/west/run.py --check
~~~

| 要追问的事 | 打开 `study/west/` 下哪个文件 | 拿电钻 T-101 核对 |
| --- | --- | --- |
| 谁说电钻放在东区 | `data.ttl` | 找得到 keptAt，找不到 stores |
| 反向边和类型从哪来 | `ontology.ttl` | 查 inverseOf 和 StoredTool 的 equivalentClass |
| 哪几个条件决定能否显示 | `find-tools.rq` | 要 stores、类型、编号三处共用同一件实物 |
| 缺编号由谁指出 | `shapes.ttl` | 从 targetClass 走到 assetCode 的 minCount |

最后看 `run.py`。它先读前两份图，执行相同的查询两次，中间在内存里扩展。随后重新读原始图校验，再另读一份加入 `data-invalid.ttl`。所以脚本结束后去磁盘搜索推理结果，或者去 `data.ttl` 找砂光机，都会找不到。把三栏笔记各加一列“用了哪张图”。

### 结果不同时从哪里查

- 找不到模块时，用当前环境的 `python -m pip install -r requirements.txt` 安装依赖。
- 推理后仍然是零行时，先检查是否在未改动的 `examples/tool-library` 目录运行脚本，查询中的前缀应为 `https://example.org/tool-library#`。
- 下章改数据时，用目录副本并去掉 `--check`。这个开关核对的是原始案例的预期结果。

---

[← 上一节 · 第二阶段过关　修好一份能打开的错误本体](11b-repair.md) · [下一节 · 第十三章　用 SPARQL 查询，用 SHACL 校验 →](13-query-validation.md)
