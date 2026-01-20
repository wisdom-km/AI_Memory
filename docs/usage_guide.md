# 🧠 AI Memory 使用指南

## 三种使用方式

### 🎯 方式 1：对话中让 AI 保存

> "请把这段对话保存到 AI Memory，标签：xxx"

### 🎯 方式 2：命令行

```bash
cd /home/kong/Desktop/TestAgent/AI_Memory

# 保存
python3 src/cli.py save "标题" "问题" "回复" --tags tag1,tag2

# 搜索
python3 src/cli.py search --tag memory
python3 src/cli.py search --date 2026-01
python3 src/cli.py search --keyword "Docker"

# 查看
python3 src/cli.py recent
python3 src/cli.py tags
python3 src/cli.py stats
```

### 🎯 方式 3：Python API

```python
import sys
sys.path.insert(0, "/home/kong/Desktop/TestAgent/AI_Memory/src")
from memory_manager import MemoryManager

m = MemoryManager("/home/kong/Desktop/TestAgent/AI_Memory")

m.save_memory(
    title="学习笔记",
    user_message="问题",
    ai_response="回答",
    tags=["tag1"],
    key_points=["要点1"]
)
```

## 📂 文件位置

| 内容     | 路径                            |
| -------- | ------------------------------- |
| 对话记录 | `data/conversations/2026-01.md` |
| 标签索引 | `data/tags/*.md`                |
| 知识库   | `data/knowledge_base/`          |
