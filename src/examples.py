#!/usr/bin/env python3
"""
示例：使用 AI Memory System
"""

from memory_manager import MemoryManager
from pathlib import Path


def main():
    print("🧠 AI Memory System - 示例\n")
    
    m = MemoryManager(str(Path(__file__).parent))
    
    # 示例 1: 保存对话
    print("📝 示例 1: 保存对话记忆")
    m.save_memory(
        title="MemOS 项目介绍",
        user_message="请详细讲解 MemOS 项目",
        ai_response="MemOS 是一个面向 LLMs 和 AI Agents 的记忆操作系统...",
        tags=["memos", "ai", "architecture"],
        key_points=["统一记忆 API", "多模态支持", "图结构存储"]
    )
    print("✓ 已保存\n")
    
    # 示例 2: 再保存一条
    print("📝 示例 2: 保存第二条记忆")
    m.save_memory(
        title="本地记忆方案讨论",
        user_message="可以用 MD 文件实现本地记忆吗？",
        ai_response="完全可行！使用分文件存储方案，支持标签检索和 Git 版本控制...",
        tags=["memory", "markdown", "local"],
        key_points=["轻量级", "可读性强", "Git 版本控制"]
    )
    print("✓ 已保存\n")
    
    # 示例 3: 按标签搜索
    print("🔍 示例 3: 按标签搜索")
    result = m.search_by_tag("memory")
    print(f"标签 'memory':\n{result[:300] if result else '未找到'}...\n")
    
    # 示例 4: 关键词搜索
    print("🔍 示例 4: 关键词搜索")
    results = m.search_keyword("MemOS")
    print(f"找到 {len(results)} 条包含 'MemOS' 的记录\n")
    
    # 示例 5: 最近对话
    print("📊 示例 5: 最近对话")
    recent = m.get_recent(2)
    print(f"{recent[:400]}...\n")
    
    # 示例 6: 统计
    print("📊 示例 6: 统计信息")
    stats = m.stats()
    print(f"对话文件: {stats['conversations']}, 标签: {stats['tags']}, 知识库: {stats['knowledge']}")
    
    print("\n✅ 示例运行完成！")
    print("💡 查看 conversations/ 和 tags/ 目录查看生成的文件")


if __name__ == "__main__":
    main()
