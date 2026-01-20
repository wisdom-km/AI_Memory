# 🧠 AI Memory System

轻量级本地 AI 记忆系统，用户主动控制何时保存记忆。

## ✨ 特性

- 📝 **用户主动保存** - 你决定哪些对话值得记住
- 🔍 **多维度检索** - 按标签、日期、关键词搜索
- 🏷️ **智能标签** - 自动索引，快速定位
- 🔄 **Git 版本控制** - 自动提交，可追溯历史
- 🎯 **向量搜索** - 可选 ChromaDB 语义检索

## 📁 目录结构

```
AI_Memory/
├── memory_manager.py    # 核心管理器
├── cli.py               # 命令行工具
├── vector_search.py     # 向量搜索（可选）
├── config.yaml          # 配置文件
├── user_profile.md      # 用户画像
├── conversations/       # 对话记录（按月）
├── tags/                # 标签索引
└── knowledge_base/      # 知识库
```

## 🚀 快速开始

### 安装依赖

```bash
pip install pyyaml
# 可选（向量搜索）
pip install chromadb
```

### Python API

```python
from memory_manager import MemoryManager

m = MemoryManager()

# 保存对话（用户主动调用）
m.save_memory(
    title="学习 Docker",
    user_message="如何优化镜像大小？",
    ai_response="使用多阶段构建...",
    tags=["docker", "learning"],
    key_points=["多阶段构建", "选择轻量基础镜像"]
)

# 搜索
m.search_by_tag("docker")          # 按标签
m.search_by_date(2026, 1)          # 按日期
m.search_keyword("Docker")         # 按关键词
m.get_recent(5)                    # 最近对话

# 统计
m.stats()
```

### 命令行

```bash
# 保存对话
python cli.py save "标题" "用户消息" "AI回复" --tags tag1,tag2

# 搜索
python cli.py search --tag memory
python cli.py search --date 2026-01
python cli.py search --keyword "Docker"

# 其他
python cli.py recent              # 最近对话
python cli.py tags                # 所有标签
python cli.py stats               # 统计
```

## 🎯 向量搜索（可选）

```python
from vector_search import VectorSearch
from pathlib import Path

vs = VectorSearch("/path/to/AI_Memory")

# 从 MD 文件同步
vs.sync_from_md(Path("conversations"))

# 语义搜索
results = vs.search("如何让 AI 记住用户偏好？", n=5)
```

## ⚙️ 配置

编辑 `config.yaml`:

```yaml
user:
  name: "Kong"

memory:
  auto_git_commit: true    # 自动 Git 提交

vector_search:
  enabled: false           # 是否启用向量搜索
```

## 📄 License

MIT
