<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License" />
  <img src="https://img.shields.io/badge/Dependencies-0-orange.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/Languages-7-purple.svg" alt="7 Languages" />
  <img src="https://img.shields.io/badge/Status-Beta-yellow.svg" alt="Beta" />
</p>

<h1 align="center">CodeGraph-Pilot</h1>

<p align="center">
  <b>轻量级代码知识图谱智能构建与导航引擎</b><br/>
  <i>Lightweight Code Knowledge Graph Intelligent Construction & Navigation Engine</i>
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> | <a href="#繁體中文">繁體中文</a> | <a href="#english">English</a>
</p>

---

<a id="简体中文"></a>

## 🎉 项目介绍

**CodeGraph-Pilot** 是一款轻量级代码知识图谱智能构建与导航引擎，帮助开发者快速理解复杂代码库的结构与依赖关系。

### 🔍 我们解决什么问题？

在日常开发中，你是否遇到过以下痛点：

- **上下文窗口受限**：面对一个陌生的百万行代码库，从哪里开始阅读？AI 编码助手的上下文窗口也难以容纳整个项目的结构信息。
- **代码理解困难**：模块之间的依赖关系错综复杂，改一行代码可能牵一发而动全身，却无从知晓影响范围。
- **变更影响不确定**：重构或修改某个模块时，无法快速评估哪些下游模块会受到影响，只能靠经验和运气。

### 💡 CodeGraph-Pilot 的核心价值

CodeGraph-Pilot 通过构建**代码知识图谱**，将代码库中的函数、类、模块及其依赖关系转化为可查询、可分析、可导航的图结构数据：

- 📊 **可视化理解**：通过 TUI 仪表盘直观浏览代码结构
- 🔍 **智能搜索**：支持关键词和模糊匹配，快速定位代码元素
- 🔮 **影响预测**：修改前即可预知变更波及范围，降低回归风险
- 📦 **多格式导出**：支持 JSON / Markdown / HTML，方便集成到文档和 CI 流程

### 🌟 差异化亮点

| 特性 | CodeGraph-Pilot | 其他工具 |
|------|:-:|:-:|
| 零外部依赖 | ✅ | ❌ 大多需要 tree-sitter、JDK 等 |
| 多语言支持 | ✅ 7 种语言 | ⚠️ 通常仅 1-3 种 |
| TUI 交互式仪表盘 | ✅ | ❌ 多为命令行输出 |
| 变更影响预测 | ✅ | ⚠️ 少数工具支持 |
| 纯 Python 标准库 | ✅ | ❌ |

### 🧭 灵感来源

随着 AI 编码助手（如 GitHub Copilot、Cursor 等）的普及，**代码知识图谱**作为为 AI 提供代码结构上下文的关键技术，正受到越来越多的关注。CodeGraph-Pilot 旨在打造一个零门槛、开箱即用的代码图谱工具，既可独立使用，也可作为 AI 编码流水线的基础组件。

---

## ✨ 核心特性

### 🗺️ 多语言 AST 解析
支持 **7 种主流编程语言**的代码解析，自动提取函数、类、模块、变量等代码元素及其依赖关系：
- **Python** — 使用 `ast` 标准库进行精确解析
- **JavaScript / TypeScript** — 基于 Regex 的智能模式匹配
- **Go** — 解析函数、结构体、接口、包导入
- **Java** — 解析类、接口、方法、字段、导入
- **Rust** — 解析函数、结构体、trait、impl、mod
- **C/C++** — 解析函数、结构体、类、include/引用

### 🔍 智能搜索引擎
内置基于 **Levenshtein 编辑距离**的模糊搜索引擎，支持：
- **精确匹配**：完全匹配节点名称，权重最高
- **前缀匹配**：名称以查询词开头
- **子串匹配**：查询词包含在名称或文件路径中
- **模糊匹配**：基于编辑距离的相似度计算
- **类型过滤**：按 function / class / module / variable 筛选

### 🔮 变更影响预测
基于依赖图的反向传播算法（BFS），预测代码变更的影响范围：
- **严重等级排序**：HIGH / MEDIUM / LOW 三级影响评估
- **直接依赖分析**：识别直接依赖目标的一级影响节点
- **间接依赖追踪**：递归追踪二级及以上的传递性影响
- **影响半径计算**：量化变更的传播深度

### 📊 交互式 TUI 仪表盘
基于 `curses` 库的终端交互式仪表盘，提供：
- **分屏布局**：左侧节点列表 + 右侧详情面板
- **键盘导航**：方向键浏览、Enter 展开、Tab 切换面板
- **实时搜索**：按 `/` 进入搜索模式，即时过滤节点
- **依赖浏览**：查看选中节点的上下游依赖关系

### 📦 多格式导出
支持将知识图谱导出为多种格式，方便集成到不同工作流：
- **JSON**：结构化数据，适合程序化处理和 API 集成
- **Markdown**：可读性强的文档格式，适合代码审查
- **HTML**：可视化交互式报告，适合分享和展示

### ⚡ 零外部依赖
整个项目**仅使用 Python 标准库**，无需安装任何第三方包：
- 最大可移植性，任何 Python 3.9+ 环境即可运行
- 零安装摩擦，`pip install` 后立即可用
- 无版本冲突风险，不与其他工具产生依赖冲突

### 🧮 依赖分析
内置丰富的依赖分析指标：
- **耦合度分析**：计算文件间的 Afferent Coupling (Ca) 和 Efferent Coupling (Ce)
- **内聚度评估**：衡量文件内部元素的相关性
- **不稳定度指标**：Ce / (Ca + Ce)，评估模块的稳定性
- **耦合矩阵**：生成文件间的耦合关系矩阵
- **层级架构检测**：基于依赖模式自动识别稳定层、中间层和不稳定层

### 🔄 循环依赖检测
通过图遍历算法检测依赖图中的循环依赖，帮助识别需要重构的模块。

---

## 🚀 快速开始

### 环境要求

- **Python 3.9+**（推荐 3.10 或更高版本）
- 支持 Linux / macOS / Windows
- TUI 仪表盘需要支持 curses 的终端环境

### 安装

```bash
# 从 PyPI 安装（推荐）
pip install codegraph-pilot

# 或从源码安装
git clone https://github.com/your-org/codegraph-pilot.git
cd codegraph-pilot
pip install .
```

### 快速扫描

```bash
# 扫描当前目录
codegraph-pilot scan .

# 扫描指定项目
codegraph-pilot scan /path/to/your/project

# 指定扫描深度和排除目录
codegraph-pilot scan ./my-project --depth 5 --exclude tests docs vendor
```

### 智能搜索

```bash
# 关键词搜索
codegraph-pilot search "authenticate"

# 按类型过滤
codegraph-pilot search "User" --type class

# 限制结果数量
codegraph-pilot search "parse" --limit 10
```

### 变更影响分析

```bash
# 分析单个文件的影响范围
codegraph-pilot impact src/auth/handler.py

# 指定分析深度
codegraph-pilot impact src/utils/helper.py --depth 5
```

### TUI 仪表盘

```bash
# 启动交互式仪表盘
codegraph-pilot dashboard
```

### 导出报告

```bash
# 导出为 HTML 报告
codegraph-pilot export html --output report.html

# 导出为 Markdown
codegraph-pilot export markdown --output graph.md

# 导出为 JSON 数据
codegraph-pilot export json --output graph.json
```

### 统计信息

```bash
# 查看代码库统计
codegraph-pilot stats

# 查看指定项目的统计
codegraph-pilot stats /path/to/project
```

---

## 📖 详细使用指南

### CLI 选项一览

| 选项 | 说明 | 示例 |
|------|------|------|
| `--depth` | 最大目录扫描深度（-1 为不限制） | `--depth 3` |
| `--exclude` | 排除的目录/文件模式 | `--exclude tests vendor` |
| `--output, -o` | 输出文件路径 | `-o result.json` |
| `--format` | 导出格式（json/markdown/html） | `export html` |
| `--limit` | 搜索结果最大数量 | `--limit 20` |
| `--type` | 节点类型过滤 | `--type function` |
| `--graph-file, -g` | 指定图谱数据文件路径 | `-g .codegraph/graph.json` |
| `--languages` | 仅解析指定语言 | `--languages python go` |

### 高级搜索

搜索引擎支持多维度查询，结果按相关性评分排序：

```bash
# 精确搜索 — 完全匹配名称
codegraph-pilot search "GraphEngine"

# 模糊搜索 — 即使拼写有误也能找到
codegraph-pilot search "GrafEngin"

# 文件路径搜索 — 查询词会匹配文件路径
codegraph-pilot search "parser"

# 组合过滤 — 指定类型 + 限制数量
codegraph-pilot search "handle" --type function --limit 5
```

**搜索结果示例：**

```
Search results for 'authenticate' (5 found):

Score    Type         Name                                    File
----------------------------------------------------------------------------------------------------
1.00     function     authenticate                             src/auth/service.py
0.85     function     authenticate_user                        src/auth/handler.py
0.72     class        AuthenticationMiddleware                 src/middleware/auth.py
0.60     function     check_authentication                    src/utils/verify.py
0.45     variable     auth_token                               src/config/settings.py
```

### 变更影响分析

影响预测器通过 BFS 算法在依赖图上进行反向传播，识别所有直接和间接依赖目标节点的代码元素：

```bash
codegraph-pilot impact src/auth/service.py --depth 3
```

**输出示例：**

```
Impact Analysis for 'src/auth/service.py'
============================================================
  Direct dependents:   4
  Indirect dependents: 7
  Impact radius:       3
  Total affected:      11

Severity  Type         Name                                    File
----------------------------------------------------------------------------------------------------
HIGH      function     login_handler                            src/api/routes.py
HIGH      function     register_user                            src/api/routes.py
HIGH      class        AuthService                              src/services/user.py
HIGH      function     verify_token                             src/middleware/auth.py
MEDIUM    function     get_current_user                         src/api/decorators.py
MEDIUM    class        UserSerializer                           src/api/serializers.py
MEDIUM    function     refresh_token                            src/api/routes.py
LOW       function     health_check                             src/api/health.py
LOW       class        AdminPanel                               src/admin/views.py
```

### TUI 仪表盘操作指南

启动仪表盘后，使用以下快捷键进行交互：

| 按键 | 功能 |
|------|------|
| `↑` / `k` | 向上移动光标 |
| `↓` / `j` | 向下移动光标 |
| `PageUp` | 向上翻页 |
| `PageDown` | 向下翻页 |
| `Enter` / `e` | 展开/折叠选中节点 |
| `Tab` | 在列表面板和详情面板之间切换焦点 |
| `/` / `F5` | 进入搜索模式 |
| `Esc` | 退出搜索模式 / 退出仪表盘 |
| `q` | 退出仪表盘 |

> **注意**：TUI 仪表盘需要终端支持 `curses` 库。Windows 用户建议使用 Windows Terminal 或 Git Bash；macOS 和 Linux 的默认终端均支持。

### 导出格式说明

| 格式 | 适用场景 | 特点 |
|------|----------|------|
| **JSON** | API 集成、程序化处理 | 完整的结构化图谱数据 |
| **Markdown** | 代码审查、文档归档 | 可读性强，支持版本对比 |
| **HTML** | 团队分享、CI 报告 | 可视化展示，支持浏览器查看 |

---

## 💡 设计思路与迭代规划

### 设计哲学：「通过图结构理解代码」

代码的本质不是文本，而是**结构化的关系网络**。函数调用函数、类继承类、模块导入模块——这些关系构成了代码的「骨架」。CodeGraph-Pilot 的核心理念就是将代码还原为图结构，让开发者通过**导航关系**而非**阅读文本**来理解代码库。

### 为什么选择纯 Python 标准库？

1. **最大可移植性**：无需编译 tree-sitter、无需安装 JDK，任何有 Python 的环境即可运行
2. **零安装摩擦**：`pip install` 后立即可用，不会因为依赖冲突导致安装失败
3. **安全可控**：不引入任何第三方代码，降低供应链安全风险
4. **CI/CD 友好**：在 Docker 容器、CI 环境中零配置即可使用

### 为什么非 Python 语言使用 Regex 解析？

在零依赖的约束下，我们为 Python 使用了精确的 `ast` 标准库解析，而其他语言则采用基于 Regex 的模式匹配。这是一个**准确性与实用性之间的权衡**：

- 对于大多数场景（函数签名、类定义、import 语句），Regex 能提供足够好的提取效果
- 图谱的目的是**宏观理解**而非**微观分析**，90% 的准确率已经能显著帮助开发者理解项目结构
- 未来计划通过插件系统支持 tree-sitter 等精确解析器，作为可选增强

### 迭代规划

- [ ] **LLM 集成**：接入大语言模型，支持自然语言代码查询（如「找到所有处理用户认证的函数」）
- [ ] **Git 历史分析**：结合 Git 提交记录，追踪代码演化轨迹和热点文件
- [ ] **VS Code 扩展**：在编辑器内直接浏览知识图谱，提升开发体验
- [ ] **Web 可视化**：基于 Web 的交互式图谱可视化，支持团队在线协作
- [ ] **插件系统**：支持自定义解析器和分析器，扩展语言和功能支持
- [ ] **增量更新**：仅解析变更文件，大幅提升大型项目的扫描速度
- [ ] **代码度量增强**：圈复杂度、认知复杂度等更多代码质量指标

### 社区贡献方向

我们欢迎以下方向的贡献：

- 🌍 **新语言解析器**：为 Ruby、PHP、Swift、Kotlin 等语言添加解析支持
- 🎨 **可视化增强**：改进 HTML 导出的样式和交互性
- 📊 **分析算法**：更智能的影响预测和架构分析算法
- 📝 **文档完善**：教程、最佳实践、案例分析
- 🐛 **Bug 修复**：提升各语言解析器的准确性和鲁棒性

---

## 📦 打包与部署指南

CodeGraph-Pilot 是一个 CLI 工具/库，无需 Release 发布流程。

### 从源码安装

```bash
git clone https://github.com/your-org/codegraph-pilot.git
cd codegraph-pilot
pip install .
```

### 通过 pip 安装

```bash
pip install codegraph-pilot
```

### 开发环境搭建

```bash
# 克隆仓库
git clone https://github.com/your-org/codegraph-pilot.git
cd codegraph-pilot

# 安装（开发模式）
make install

# 运行测试
make test

# 代码检查
make lint

# 清理生成文件
make clean
```

### 兼容环境

| 环境 | 最低版本 | 说明 |
|------|----------|------|
| Python | 3.9+ | 推荐 3.10+ |
| 操作系统 | Linux / macOS / Windows | 跨平台支持 |
| 终端 | 支持 curses | TUI 仪表盘需要 |

> **注意**：TUI 仪表盘功能需要终端支持 `curses` 库。Linux 和 macOS 的默认终端均支持；Windows 用户建议使用 Windows Terminal、Git Bash 或 WSL。

---

## 🤝 贡献指南

我们欢迎并感谢每一位贡献者！请遵循以下规范：

### 提交 PR

1. **Fork** 本仓库并创建特性分支：`git checkout -b feature/your-feature`
2. **编写代码**并确保通过所有测试：`make test`
3. **提交信息**遵循 [Angular 提交规范](https://conventionalcommits.org/)：
   ```
   feat(parser): add support for Ruby language parsing
   fix(search): correct fuzzy matching score calculation
   docs(readme): update installation instructions
   test(impact): add edge case tests for circular dependencies
   refactor(graph): optimize adjacency list construction
   ```
4. **推送**到你的 Fork 并提交 **Pull Request**

### 提交 Issue

- 使用清晰的标题描述问题
- 附上复现步骤和期望行为
- 包含运行环境信息（Python 版本、操作系统等）
- 如有错误日志，请粘贴完整堆栈信息

### 代码风格

- 遵循 **PEP 8** 编码规范
- 所有公共函数和方法必须包含 **docstring**
- 类型注解覆盖所有函数签名
- 单元测试覆盖核心逻辑

### 提交信息规范

采用 **Angular 风格**的提交信息格式：

```
<type>(<scope>): <subject>

<body>
```

**type** 可选值：`feat` | `fix` | `docs` | `style` | `refactor` | `test` | `chore`

---

## 📄 开源协议

本项目基于 [MIT License](./LICENSE) 开源。

```
MIT License

Copyright (c) 2024 CodeGraph-Pilot Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

<a id="繁體中文"></a>

## 🎉 專案介紹

**CodeGraph-Pilot** 是一款輕量級程式碼知識圖譜智慧建構與導航引擎，協助開發者快速理解複雜程式碼庫的結構與依賴關係。

### 🔍 我們解決什麼問題？

在日常開發中，你是否遇到過以下痛點：

- **上下文視窗受限**：面對一個陌生的百萬行程式碼庫，從何處開始閱讀？AI 編碼助手的上下文視窗也難以容納整個專案的結構資訊。
- **程式碼理解困難**：模組之間的依賴關係錯綜複雜，改一行程式碼可能牽一髮而動全身，卻無從得知影響範圍。
- **變更影響不確定**：重構或修改某個模組時，無法快速評估哪些下游模組會受到影響，只能靠經驗與運氣。

### 💡 CodeGraph-Pilot 的核心價值

CodeGraph-Pilot 透過建構**程式碼知識圖譜**，將程式碼庫中的函式、類別、模組及其依賴關係轉化為可查詢、可分析、可導航的圖結構資料：

- 📊 **視覺化理解**：透過 TUI 儀表板直觀瀏覽程式碼結構
- 🔍 **智慧搜尋**：支援關鍵字與模糊比對，快速定位程式碼元素
- 🔮 **影響預測**：修改前即可預知變更波及範圍，降低回歸風險
- 📦 **多格式匯出**：支援 JSON / Markdown / HTML，方便整合到文件與 CI 流程

### 🌟 差異化亮點

| 特性 | CodeGraph-Pilot | 其他工具 |
|------|:-:|:-:|
| 零外部依賴 | ✅ | ❌ 大多需要 tree-sitter、JDK 等 |
| 多語言支援 | ✅ 7 種語言 | ⚠️ 通常僅 1-3 種 |
| TUI 互動式儀表板 | ✅ | ❌ 多為命令列輸出 |
| 變更影響預測 | ✅ | ⚠️ 少數工具支援 |
| 純 Python 標準庫 | ✅ | ❌ |

### 🧭 靈感來源

隨著 AI 編碼助手（如 GitHub Copilot、Cursor 等）的普及，**程式碼知識圖譜**作為為 AI 提供程式碼結構上下文的關鍵技術，正受到越來越多的關注。CodeGraph-Pilot 旨在打造一個零門檻、開箱即用的程式碼圖譜工具，既可獨立使用，也可作為 AI 編碼流水線的基礎元件。

---

## ✨ 核心特性

### 🗺️ 多語言 AST 解析
支援 **7 種主流程式語言**的程式碼解析，自動提取函式、類別、模組、變數等程式碼元素及其依賴關係：
- **Python** — 使用 `ast` 標準庫進行精確解析
- **JavaScript / TypeScript** — 基於 Regex 的智慧模式比對
- **Go** — 解析函式、結構體、介面、套件匯入
- **Java** — 解析類別、介面、方法、欄位、匯入
- **Rust** — 解析函式、結構體、trait、impl、mod
- **C/C++** — 解析函式、結構體、類別、include/引用

### 🔍 智慧搜尋引擎
內建基於 **Levenshtein 編輯距離**的模糊搜尋引擎，支援：
- **精確比對**：完全比對節點名稱，權重最高
- **前綴比對**：名稱以查詢詞開頭
- **子字串比對**：查詢詞包含在名稱或檔案路徑中
- **模糊比對**：基於編輯距離的相似度計算
- **類型篩選**：按 function / class / module / variable 篩選

### 🔮 變更影響預測
基於依賴圖的反向傳播演算法（BFS），預測程式碼變更的影響範圍：
- **嚴重等級排序**：HIGH / MEDIUM / LOW 三級影響評估
- **直接依賴分析**：識別直接依賴目標的一級影響節點
- **間接依賴追蹤**：遞迴追蹤二級及以上的傳遞性影響
- **影響半徑計算**：量化變更的傳播深度

### 📊 互動式 TUI 儀表板
基於 `curses` 函式庫的終端互動式儀表板，提供：
- **分屏佈局**：左側節點列表 + 右側詳情面板
- **鍵盤導航**：方向鍵瀏覽、Enter 展開、Tab 切換面板
- **即時搜尋**：按 `/` 進入搜尋模式，即時過濾節點
- **依賴瀏覽**：檢視選中節點的上下游依賴關係

### 📦 多格式匯出
支援將知識圖譜匯出為多種格式，方便整合到不同工作流程：
- **JSON**：結構化資料，適合程式化處理與 API 整合
- **Markdown**：可讀性強的文件格式，適合程式碼審查
- **HTML**：視覺化互動式報告，適合分享與展示

### ⚡ 零外部依賴
整個專案**僅使用 Python 標準庫**，無需安裝任何第三方套件：
- 最大可攜性，任何 Python 3.9+ 環境即可執行
- 零安裝摩擦，`pip install` 後立即可用
- 無版本衝突風險，不與其他工具產生依賴衝突

### 🧮 依賴分析
內建豐富的依賴分析指標：
- **耦合度分析**：計算檔案間的 Afferent Coupling (Ca) 與 Efferent Coupling (Ce)
- **內聚度評估**：衡量檔案內部元素的相關性
- **不穩定度指標**：Ce / (Ca + Ce)，評估模組的穩定性
- **耦合矩陣**：生成檔案間的耦合關係矩陣
- **分層架構偵測**：基於依賴模式自動識別穩定層、中間層與不穩定層

### 🔄 循環依賴偵測
透過圖遍歷演算法偵測依賴圖中的循環依賴，協助識別需要重構的模組。

---

## 🚀 快速開始

### 環境需求

- **Python 3.9+**（建議 3.10 或更高版本）
- 支援 Linux / macOS / Windows
- TUI 儀表板需要支援 curses 的終端環境

### 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install codegraph-pilot

# 或從原始碼安裝
git clone https://github.com/your-org/codegraph-pilot.git
cd codegraph-pilot
pip install .
```

### 快速掃描

```bash
# 掃描當前目錄
codegraph-pilot scan .

# 掃描指定專案
codegraph-pilot scan /path/to/your/project

# 指定掃描深度與排除目錄
codegraph-pilot scan ./my-project --depth 5 --exclude tests docs vendor
```

### 智慧搜尋

```bash
# 關鍵字搜尋
codegraph-pilot search "authenticate"

# 按類型篩選
codegraph-pilot search "User" --type class

# 限制結果數量
codegraph-pilot search "parse" --limit 10
```

### 變更影響分析

```bash
# 分析單一檔案的影響範圍
codegraph-pilot impact src/auth/handler.py

# 指定分析深度
codegraph-pilot impact src/utils/helper.py --depth 5
```

### TUI 儀表板

```bash
# 啟動互動式儀表板
codegraph-pilot dashboard
```

### 匯出報告

```bash
# 匯出為 HTML 報告
codegraph-pilot export html --output report.html

# 匯出為 Markdown
codegraph-pilot export markdown --output graph.md

# 匯出為 JSON 資料
codegraph-pilot export json --output graph.json
```

### 統計資訊

```bash
# 檢視程式碼庫統計
codegraph-pilot stats

# 檢視指定專案的統計
codegraph-pilot stats /path/to/project
```

---

## 📖 詳細使用指南

### CLI 選項一覽

| 選項 | 說明 | 範例 |
|------|------|------|
| `--depth` | 最大目錄掃描深度（-1 為不限制） | `--depth 3` |
| `--exclude` | 排除的目錄/檔案模式 | `--exclude tests vendor` |
| `--output, -o` | 輸出檔案路徑 | `-o result.json` |
| `--format` | 匯出格式（json/markdown/html） | `export html` |
| `--limit` | 搜尋結果最大數量 | `--limit 20` |
| `--type` | 節點類型篩選 | `--type function` |
| `--graph-file, -g` | 指定圖譜資料檔案路徑 | `-g .codegraph/graph.json` |
| `--languages` | 僅解析指定語言 | `--languages python go` |

### 進階搜尋

搜尋引擎支援多維度查詢，結果按相關性評分排序：

```bash
# 精確搜尋 — 完全比對名稱
codegraph-pilot search "GraphEngine"

# 模糊搜尋 — 即使拼字有誤也能找到
codegraph-pilot search "GrafEngin"

# 檔案路徑搜尋 — 查詢詞會比對檔案路徑
codegraph-pilot search "parser"

# 組合篩選 — 指定類型 + 限制數量
codegraph-pilot search "handle" --type function --limit 5
```

**搜尋結果範例：**

```
Search results for 'authenticate' (5 found):

Score    Type         Name                                    File
----------------------------------------------------------------------------------------------------
1.00     function     authenticate                             src/auth/service.py
0.85     function     authenticate_user                        src/auth/handler.py
0.72     class        AuthenticationMiddleware                 src/middleware/auth.py
0.60     function     check_authentication                    src/utils/verify.py
0.45     variable     auth_token                               src/config/settings.py
```

### 變更影響分析

影響預測器透過 BFS 演算法在依賴圖上進行反向傳播，識別所有直接與間接依賴目標節點的程式碼元素：

```bash
codegraph-pilot impact src/auth/service.py --depth 3
```

**輸出範例：**

```
Impact Analysis for 'src/auth/service.py'
============================================================
  Direct dependents:   4
  Indirect dependents: 7
  Impact radius:       3
  Total affected:      11

Severity  Type         Name                                    File
----------------------------------------------------------------------------------------------------
HIGH      function     login_handler                            src/api/routes.py
HIGH      function     register_user                            src/api/routes.py
HIGH      class        AuthService                              src/services/user.py
HIGH      function     verify_token                             src/middleware/auth.py
MEDIUM    function     get_current_user                         src/api/decorators.py
MEDIUM    class        UserSerializer                           src/api/serializers.py
MEDIUM    function     refresh_token                            src/api/routes.py
LOW       function     health_check                             src/api/health.py
LOW       class        AdminPanel                               src/admin/views.py
```

### TUI 儀表板操作指南

啟動儀表板後，使用以下快速鍵進行互動：

| 按鍵 | 功能 |
|------|------|
| `↑` / `k` | 向上移動游標 |
| `↓` / `j` | 向下移動游標 |
| `PageUp` | 向上翻頁 |
| `PageDown` | 向下翻頁 |
| `Enter` / `e` | 展開/折疊選中節點 |
| `Tab` | 在列表面板與詳情面板之間切換焦點 |
| `/` / `F5` | 進入搜尋模式 |
| `Esc` | 退出搜尋模式 / 退出儀表板 |
| `q` | 退出儀表板 |

> **注意**：TUI 儀表板需要終端支援 `curses` 函式庫。Windows 使用者建議使用 Windows Terminal 或 Git Bash；macOS 與 Linux 的預設終端均支援。

### 匯出格式說明

| 格式 | 適用場景 | 特點 |
|------|----------|------|
| **JSON** | API 整合、程式化處理 | 完整的結構化圖譜資料 |
| **Markdown** | 程式碼審查、文件歸檔 | 可讀性強，支援版本比對 |
| **HTML** | 團隊分享、CI 報告 | 視覺化展示，支援瀏覽器檢視 |

---

## 💡 設計思路與迭代規劃

### 設計哲學：「透過圖結構理解程式碼」

程式碼的本質不是文字，而是**結構化的關係網路**。函式呼叫函式、類別繼承類別、模組匯入模組——這些關係構成了程式碼的「骨架」。CodeGraph-Pilot 的核心理念就是將程式碼還原為圖結構，讓開發者透過**導航關係**而非**閱讀文字**來理解程式碼庫。

### 為什麼選擇純 Python 標準庫？

1. **最大可攜性**：無需編譯 tree-sitter、無需安裝 JDK，任何有 Python 的環境即可執行
2. **零安裝摩擦**：`pip install` 後立即可用，不會因為依賴衝突導致安裝失敗
3. **安全可控**：不引入任何第三方程式碼，降低供應鏈安全風險
4. **CI/CD 友善**：在 Docker 容器、CI 環境中零設定即可使用

### 為什麼非 Python 語言使用 Regex 解析？

在零依賴的約束下，我們為 Python 使用了精確的 `ast` 標準庫解析，而其他語言則採用基於 Regex 的模式比對。這是一個**準確性與實用性之間的權衡**：

- 對於大多數場景（函式簽章、類別定義、import 語句），Regex 能提供足夠好的提取效果
- 圖譜的目的是**宏觀理解**而非**微觀分析**，90% 的準確率已經能顯著幫助開發者理解專案結構
- 未來計畫透過外掛系統支援 tree-sitter 等精確解析器，作為可選增強

### 迭代規劃

- [ ] **LLM 整合**：接入大型語言模型，支援自然語言程式碼查詢（如「找到所有處理使用者認證的函式」）
- [ ] **Git 歷史分析**：結合 Git 提交記錄，追蹤程式碼演化軌跡與熱點檔案
- [ ] **VS Code 擴充功能**：在編輯器內直接瀏覽知識圖譜，提升開發體驗
- [ ] **Web 視覺化**：基於 Web 的互動式圖譜視覺化，支援團隊線上協作
- [ ] **外掛系統**：支援自訂解析器與分析器，擴展語言與功能支援
- [ ] **增量更新**：僅解析變更檔案，大幅提升大型專案的掃描速度
- [ ] **程式碼度量增強**：圈複雜度、認知複雜度等更多程式碼品質指標

### 社群貢獻方向

我們歡迎以下方向的貢獻：

- 🌍 **新語言解析器**：為 Ruby、PHP、Swift、Kotlin 等語言新增解析支援
- 🎨 **視覺化增強**：改善 HTML 匯出的樣式與互動性
- 📊 **分析演算法**：更智慧的影響預測與架構分析演算法
- 📝 **文件完善**：教學、最佳實踐、案例分析
- 🐛 **Bug 修復**：提升各語言解析器的準確性與穩健性

---

## 📦 打包與部署指南

CodeGraph-Pilot 是一個 CLI 工具/函式庫，無需 Release 發布流程。

### 從原始碼安裝

```bash
git clone https://github.com/your-org/codegraph-pilot.git
cd codegraph-pilot
pip install .
```

### 透過 pip 安裝

```bash
pip install codegraph-pilot
```

### 開發環境建置

```bash
# 複製倉庫
git clone https://github.com/your-org/codegraph-pilot.git
cd codegraph-pilot

# 安裝（開發模式）
make install

# 執行測試
make test

# 程式碼檢查
make lint

# 清理產生檔案
make clean
```

### 相容環境

| 環境 | 最低版本 | 說明 |
|------|----------|------|
| Python | 3.9+ | 建議 3.10+ |
| 作業系統 | Linux / macOS / Windows | 跨平台支援 |
| 終端 | 支援 curses | TUI 儀表板需要 |

> **注意**：TUI 儀表板功能需要終端支援 `curses` 函式庫。Linux 與 macOS 的預設終端均支援；Windows 使用者建議使用 Windows Terminal、Git Bash 或 WSL。

---

## 🤝 貢獻指南

我們歡迎並感謝每一位貢獻者！請遵循以下規範：

### 提交 PR

1. **Fork** 本倉庫並建立特性分支：`git checkout -b feature/your-feature`
2. **撰寫程式碼**並確保通過所有測試：`make test`
3. **提交資訊**遵循 [Angular 提交規範](https://conventionalcommits.org/)：
   ```
   feat(parser): add support for Ruby language parsing
   fix(search): correct fuzzy matching score calculation
   docs(readme): update installation instructions
   test(impact): add edge case tests for circular dependencies
   refactor(graph): optimize adjacency list construction
   ```
4. **推送**到你的 Fork 並提交 **Pull Request**

### 回報 Issue

- 使用清晰的標題描述問題
- 附上重現步驟與期望行為
- 包含執行環境資訊（Python 版本、作業系統等）
- 如有錯誤日誌，請貼上完整堆疊資訊

### 程式碼風格

- 遵循 **PEP 8** 編碼規範
- 所有公共函式與方法必須包含 **docstring**
- 型別註解覆蓋所有函式簽章
- 單元測試覆蓋核心邏輯

### 提交資訊規範

採用 **Angular 風格**的提交資訊格式：

```
<type>(<scope>): <subject>

<body>
```

**type** 可選值：`feat` | `fix` | `docs` | `style` | `refactor` | `test` | `chore`

---

## 📄 開源協議

本專案基於 [MIT License](./LICENSE) 開源。

```
MIT License

Copyright (c) 2024 CodeGraph-Pilot Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

<a id="english"></a>

## 🎉 Introduction

**CodeGraph-Pilot** is a lightweight code knowledge graph intelligent construction and navigation engine that helps developers quickly understand the structure and dependencies of complex codebases.

### 🔍 What Problems Do We Solve?

In your daily development workflow, have you ever encountered these pain points?

- **Limited Context Window**: Facing an unfamiliar million-line codebase, where do you even start reading? AI coding assistants also struggle to fit an entire project's structure into their context windows.
- **Code Comprehension Difficulty**: Dependencies between modules are tangled and complex. Changing one line of code could trigger a cascade of side effects, yet it's impossible to know the full impact.
- **Uncertain Change Impact**: When refactoring or modifying a module, you cannot quickly assess which downstream modules will be affected, relying solely on experience and intuition.

### 💡 Core Value of CodeGraph-Pilot

CodeGraph-Pilot builds a **code knowledge graph** that transforms functions, classes, modules, and their dependencies in a codebase into queryable, analyzable, and navigable graph-structured data:

- 📊 **Visual Understanding**: Browse code structure intuitively through the TUI dashboard
- 🔍 **Intelligent Search**: Keyword and fuzzy matching to quickly locate code elements
- 🔮 **Impact Prediction**: Assess the blast radius of changes before making them, reducing regression risk
- 📦 **Multi-format Export**: JSON / Markdown / HTML output for easy integration into documentation and CI pipelines

### 🌟 Differentiation Highlights

| Feature | CodeGraph-Pilot | Other Tools |
|---------|:-:|:-:|
| Zero External Dependencies | ✅ | ❌ Most require tree-sitter, JDK, etc. |
| Multi-language Support | ✅ 7 languages | ⚠️ Typically only 1-3 |
| Interactive TUI Dashboard | ✅ | ❌ Mostly CLI output only |
| Change Impact Prediction | ✅ | ⚠️ Few tools support this |
| Pure Python Standard Library | ✅ | ❌ |

### 🧭 Inspiration

With the growing adoption of AI coding assistants (GitHub Copilot, Cursor, etc.), **code knowledge graphs** have emerged as a key technology for providing structural code context to AI agents. CodeGraph-Pilot aims to build a zero-friction, ready-to-use code graph tool that works standalone or as a foundational component in AI coding pipelines.

---

## ✨ Core Features

### 🗺️ Multi-language AST Parsing
Supports **7 mainstream programming languages** with automatic extraction of functions, classes, modules, variables, and their dependency relationships:
- **Python** — Precise parsing using the `ast` standard library
- **JavaScript / TypeScript** — Intelligent regex-based pattern matching
- **Go** — Parses functions, structs, interfaces, and package imports
- **Java** — Parses classes, interfaces, methods, fields, and imports
- **Rust** — Parses functions, structs, traits, impls, and mods
- **C/C++** — Parses functions, structs, classes, and includes/references

### 🔍 Intelligent Search Engine
Built-in fuzzy search engine based on **Levenshtein edit distance**, supporting:
- **Exact Match**: Full name match with the highest relevance score
- **Prefix Match**: Name starts with the query string
- **Substring Match**: Query found within name or file path
- **Fuzzy Match**: Similarity calculation based on edit distance
- **Type Filtering**: Filter by function / class / module / variable

### 🔮 Change Impact Prediction
Reverse-propagation algorithm (BFS) on the dependency graph to predict the blast radius of code changes:
- **Severity Ranking**: HIGH / MEDIUM / LOW three-tier impact assessment
- **Direct Dependency Analysis**: Identifies first-order impact nodes that directly depend on the target
- **Indirect Dependency Tracing**: Recursively traces second-order and beyond transitive impacts
- **Impact Radius Calculation**: Quantifies the propagation depth of changes

### 📊 Interactive TUI Dashboard
Terminal-based interactive dashboard built with `curses`, featuring:
- **Split-pane Layout**: Node list on the left + detail panel on the right
- **Keyboard Navigation**: Arrow keys to browse, Enter to expand, Tab to switch panels
- **Real-time Search**: Press `/` to enter search mode with instant node filtering
- **Dependency Browsing**: View upstream and downstream dependencies of selected nodes

### 📦 Multi-format Export
Export the knowledge graph in multiple formats for integration into different workflows:
- **JSON**: Structured data for programmatic processing and API integration
- **Markdown**: Human-readable documentation format for code reviews
- **HTML**: Visual interactive reports for sharing and presentation

### ⚡ Zero External Dependencies
The entire project uses **only the Python standard library** — no third-party packages required:
- Maximum portability: runs on any Python 3.9+ environment
- Zero installation friction: ready to use immediately after `pip install`
- No version conflict risk: no dependency conflicts with other tools

### 🧮 Dependency Analysis
Rich built-in dependency analysis metrics:
- **Coupling Analysis**: Calculates Afferent Coupling (Ca) and Efferent Coupling (Ce) between files
- **Cohesion Assessment**: Measures the relatedness of elements within a file
- **Instability Metric**: Ce / (Ca + Ce) to evaluate module stability
- **Coupling Matrix**: Generates a coupling relationship matrix between files
- **Layered Architecture Detection**: Automatically identifies stable, moderate, and unstable layers based on dependency patterns

### 🔄 Cycle Detection
Detects circular dependencies in the dependency graph through graph traversal algorithms, helping identify modules that need refactoring.

---

## 🚀 Quick Start

### Requirements

- **Python 3.9+** (3.10 or higher recommended)
- Linux / macOS / Windows support
- TUI dashboard requires a terminal with curses support

### Installation

```bash
# Install from PyPI (recommended)
pip install codegraph-pilot

# Or install from source
git clone https://github.com/your-org/codegraph-pilot.git
cd codegraph-pilot
pip install .
```

### Quick Scan

```bash
# Scan the current directory
codegraph-pilot scan .

# Scan a specific project
codegraph-pilot scan /path/to/your/project

# Specify scan depth and exclude directories
codegraph-pilot scan ./my-project --depth 5 --exclude tests docs vendor
```

### Search

```bash
# Keyword search
codegraph-pilot search "authenticate"

# Filter by type
codegraph-pilot search "User" --type class

# Limit results
codegraph-pilot search "parse" --limit 10
```

### Impact Analysis

```bash
# Analyze impact of a single file
codegraph-pilot impact src/auth/handler.py

# Specify analysis depth
codegraph-pilot impact src/utils/helper.py --depth 5
```

### TUI Dashboard

```bash
# Launch the interactive dashboard
codegraph-pilot dashboard
```

### Export

```bash
# Export as HTML report
codegraph-pilot export html --output report.html

# Export as Markdown
codegraph-pilot export markdown --output graph.md

# Export as JSON data
codegraph-pilot export json --output graph.json
```

### Stats

```bash
# View codebase statistics
codegraph-pilot stats

# View stats for a specific project
codegraph-pilot stats /path/to/project
```

---

## 📖 Detailed Usage Guide

### CLI Options Reference

| Option | Description | Example |
|--------|-------------|---------|
| `--depth` | Maximum directory scan depth (-1 for unlimited) | `--depth 3` |
| `--exclude` | Directory/file patterns to exclude | `--exclude tests vendor` |
| `--output, -o` | Output file path | `-o result.json` |
| `--format` | Export format (json/markdown/html) | `export html` |
| `--limit` | Maximum number of search results | `--limit 20` |
| `--type` | Node type filter | `--type function` |
| `--graph-file, -g` | Path to graph data file | `-g .codegraph/graph.json` |
| `--languages` | Only parse specified languages | `--languages python go` |

### Advanced Search

The search engine supports multi-dimensional queries with results ranked by relevance score:

```bash
# Exact search — full name match
codegraph-pilot search "GraphEngine"

# Fuzzy search — finds results even with typos
codegraph-pilot search "GrafEngin"

# File path search — query matches against file paths
codegraph-pilot search "parser"

# Combined filters — type + limit
codegraph-pilot search "handle" --type function --limit 5
```

**Example search output:**

```
Search results for 'authenticate' (5 found):

Score    Type         Name                                    File
----------------------------------------------------------------------------------------------------
1.00     function     authenticate                             src/auth/service.py
0.85     function     authenticate_user                        src/auth/handler.py
0.72     class        AuthenticationMiddleware                 src/middleware/auth.py
0.60     function     check_authentication                    src/utils/verify.py
0.45     variable     auth_token                               src/config/settings.py
```

### Change Impact Analysis

The impact predictor uses BFS reverse propagation on the dependency graph to identify all code elements that directly or indirectly depend on the target:

```bash
codegraph-pilot impact src/auth/service.py --depth 3
```

**Example output:**

```
Impact Analysis for 'src/auth/service.py'
============================================================
  Direct dependents:   4
  Indirect dependents: 7
  Impact radius:       3
  Total affected:      11

Severity  Type         Name                                    File
----------------------------------------------------------------------------------------------------
HIGH      function     login_handler                            src/api/routes.py
HIGH      function     register_user                            src/api/routes.py
HIGH      class        AuthService                              src/services/user.py
HIGH      function     verify_token                             src/middleware/auth.py
MEDIUM    function     get_current_user                         src/api/decorators.py
MEDIUM    class        UserSerializer                           src/api/serializers.py
MEDIUM    function     refresh_token                            src/api/routes.py
LOW       function     health_check                             src/api/health.py
LOW       class        AdminPanel                               src/admin/views.py
```

### TUI Dashboard Navigation Guide

After launching the dashboard, use the following keyboard shortcuts:

| Key | Action |
|-----|--------|
| `Up` / `k` | Move cursor up |
| `Down` / `j` | Move cursor down |
| `PageUp` | Scroll up one page |
| `PageDown` | Scroll down one page |
| `Enter` / `e` | Expand/collapse selected node |
| `Tab` | Switch focus between list and detail panels |
| `/` / `F5` | Enter search mode |
| `Esc` | Exit search mode / Exit dashboard |
| `q` | Quit dashboard |

> **Note**: The TUI dashboard requires a terminal that supports the `curses` library. Windows users should use Windows Terminal or Git Bash; macOS and Linux default terminals are fully supported.

### Export Format Descriptions

| Format | Use Case | Features |
|--------|----------|----------|
| **JSON** | API integration, programmatic processing | Complete structured graph data |
| **Markdown** | Code reviews, documentation archiving | Highly readable, supports version diffing |
| **HTML** | Team sharing, CI reports | Visual presentation, browser-viewable |

---

## 💡 Design Philosophy & Roadmap

### Design Philosophy: "Understand Code Through Graph Structure"

Code is not text — it is a **structured network of relationships**. Functions call functions, classes inherit from classes, modules import modules. These relationships form the "skeleton" of code. CodeGraph-Pilot's core philosophy is to还原 code into graph structures, enabling developers to understand codebases through **navigating relationships** rather than **reading text**.

### Why Pure Python Standard Library Only?

1. **Maximum Portability**: No need to compile tree-sitter or install JDK — runs on any environment with Python
2. **Zero Installation Friction**: Ready to use immediately after `pip install`, no dependency conflicts
3. **Security & Control**: No third-party code introduced, reducing supply chain security risks
4. **CI/CD Friendly**: Zero-configuration setup in Docker containers and CI environments

### Why Regex for Non-Python Languages?

Under the zero-dependency constraint, we use Python's precise `ast` standard library for Python parsing, while other languages use regex-based pattern matching. This is a **trade-off between accuracy and practicality**:

- For most scenarios (function signatures, class definitions, import statements), regex provides good enough extraction results
- The graph's purpose is **macro-level understanding**, not **micro-level analysis** — 90% accuracy significantly helps developers understand project structure
- Future plans include a plugin system to support tree-sitter and other precise parsers as optional enhancements

### Roadmap

- [ ] **LLM Integration**: Connect to large language models for natural language code queries (e.g., "find all functions that handle user authentication")
- [ ] **Git History Analysis**: Combine Git commit history to track code evolution trajectories and hotspot files
- [ ] **VS Code Extension**: Browse knowledge graphs directly within the editor for an enhanced development experience
- [ ] **Web Visualization**: Web-based interactive graph visualization for team collaboration
- [ ] **Plugin System**: Support custom parsers and analyzers to extend language and feature support
- [ ] **Incremental Updates**: Parse only changed files for dramatically faster scanning of large projects
- [ ] **Enhanced Code Metrics**: Cyclomatic complexity, cognitive complexity, and more code quality indicators

### Community Contribution Directions

We welcome contributions in the following areas:

- 🌍 **New Language Parsers**: Add parsing support for Ruby, PHP, Swift, Kotlin, and more
- 🎨 **Visualization Enhancements**: Improve HTML export styling and interactivity
- 📊 **Analysis Algorithms**: Smarter impact prediction and architecture analysis algorithms
- 📝 **Documentation**: Tutorials, best practices, and case studies
- 🐛 **Bug Fixes**: Improve accuracy and robustness of language parsers

---

## 📦 Packaging & Deployment

CodeGraph-Pilot is a CLI tool/library — no Release publishing workflow is needed.

### Install from Source

```bash
git clone https://github.com/your-org/codegraph-pilot.git
cd codegraph-pilot
pip install .
```

### Install via pip

```bash
pip install codegraph-pilot
```

### Development Setup

```bash
# Clone the repository
git clone https://github.com/your-org/codegraph-pilot.git
cd codegraph-pilot

# Install in development mode
make install

# Run tests
make test

# Lint check
make lint

# Clean generated files
make clean
```

### Compatible Environments

| Environment | Minimum Version | Notes |
|-------------|-----------------|-------|
| Python | 3.9+ | 3.10+ recommended |
| Operating System | Linux / macOS / Windows | Cross-platform support |
| Terminal | curses support | Required for TUI dashboard |

> **Note**: The TUI dashboard requires a terminal that supports the `curses` library. Linux and macOS default terminals are fully supported. Windows users should use Windows Terminal, Git Bash, or WSL.

---

## 🤝 Contributing

We welcome and appreciate every contributor! Please follow these guidelines:

### Submitting a PR

1. **Fork** this repository and create a feature branch: `git checkout -b feature/your-feature`
2. **Write code** and ensure all tests pass: `make test`
3. **Commit messages** should follow the [Angular Commit Convention](https://conventionalcommits.org/):
   ```
   feat(parser): add support for Ruby language parsing
   fix(search): correct fuzzy matching score calculation
   docs(readme): update installation instructions
   test(impact): add edge case tests for circular dependencies
   refactor(graph): optimize adjacency list construction
   ```
4. **Push** to your fork and submit a **Pull Request**

### Reporting Issues

- Use a clear and descriptive title
- Include reproduction steps and expected behavior
- Provide environment details (Python version, OS, etc.)
- Paste full stack traces when applicable

### Code Style

- Follow **PEP 8** coding standards
- All public functions and methods must include **docstrings**
- Type annotations required on all function signatures
- Unit tests covering core logic

### Commit Message Convention

Uses the **Angular-style** commit message format:

```
<type>(<scope>): <subject>

<body>
```

**type** options: `feat` | `fix` | `docs` | `style` | `refactor` | `test` | `chore`

---

## 📄 License

This project is licensed under the [MIT License](./LICENSE).

```
MIT License

Copyright (c) 2024 CodeGraph-Pilot Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License" />
  <img src="https://img.shields.io/badge/Dependencies-0-orange.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/Languages-7-purple.svg" alt="7 Languages" />
  <img src="https://img.shields.io/badge/Status-Beta-yellow.svg" alt="Beta" />
</p>

<p align="center">
  Made with ❤️ by CodeGraph-Pilot Team
</p>
