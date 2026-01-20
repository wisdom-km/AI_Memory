# 🧠 AI Memory System

轻量级本地 AI 记忆系统

## 📁 项目结构

```
AI_Memory/
├── README.md          # 本文件
├── config.yaml        # 配置
├── requirements.txt   # 依赖
│
├── src/               # 源代码
│   ├── memory_manager.py   # 核心管理器
│   ├── cli.py              # 命令行工具
│   ├── vector_search.py    # 向量搜索（可选）
│   └── examples.py         # 示例
│
├── data/              # 记忆数据
│   ├── conversations/      # 对话记录（按月）
│   ├── tags/               # 标签索引
│   └── knowledge_base/     # 知识库
│
└── docs/              # 文档
    ├── usage_guide.md      # 使用指南
    └── user_profile.md     # 用户画像
```

## 🚀 快速使用

```bash
cd /home/kong/Desktop/TestAgent/AI_Memory

# 保存对话
python3 src/cli.py save "标题" "用户问题" "AI回复" --tags tag1,tag2

# 搜索
python3 src/cli.py search --tag memory
python3 src/cli.py search --date 2026-01
python3 src/cli.py search --keyword "MemOS"

# 查看
python3 src/cli.py recent
python3 src/cli.py tags
python3 src/cli.py stats
```

## 📖 详细文档

- [使用指南](docs/usage_guide.md)
- [用户画像](docs/user_profile.md)

## 📄 License

MIT
