#!/usr/bin/env python3
"""
AI Memory CLI - 命令行工具

用法:
    python cli.py save "标题" "用户消息" "AI回复" --tags tag1,tag2
    python cli.py search --tag memory
    python cli.py search --date 2026-01
    python cli.py search --keyword "MemOS"
    python cli.py recent
    python cli.py tags
    python cli.py stats
"""

import argparse
from memory_manager import MemoryManager
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="AI Memory System CLI")
    subparsers = parser.add_subparsers(dest='cmd')
    
    # save 命令
    save_p = subparsers.add_parser('save', help='保存对话记忆')
    save_p.add_argument('title', help='标题')
    save_p.add_argument('user_msg', help='用户消息')
    save_p.add_argument('ai_resp', help='AI回复')
    save_p.add_argument('--tags', default='', help='标签(逗号分隔)')
    save_p.add_argument('--key-points', default='', help='要点(逗号分隔)')
    
    # search 命令
    search_p = subparsers.add_parser('search', help='搜索')
    search_p.add_argument('--tag', help='按标签')
    search_p.add_argument('--date', help='按日期 (YYYY-MM)')
    search_p.add_argument('--keyword', help='按关键词')
    
    # recent 命令
    recent_p = subparsers.add_parser('recent', help='最近对话')
    recent_p.add_argument('--limit', type=int, default=5, help='数量')
    
    # tags 命令
    subparsers.add_parser('tags', help='列出所有标签')
    
    # stats 命令
    subparsers.add_parser('stats', help='统计信息')
    
    args = parser.parse_args()
    
    m = MemoryManager(str(Path(__file__).parent))
    
    if args.cmd == 'save':
        tags = [t.strip() for t in args.tags.split(',') if t.strip()]
        kp = [k.strip() for k in args.key_points.split(',') if k.strip()]
        path = m.save_memory(args.title, args.user_msg, args.ai_resp, tags, kp)
        print(f"✓ 已保存到 {path}")
    
    elif args.cmd == 'search':
        if args.tag:
            r = m.search_by_tag(args.tag)
            print(r if r else f"未找到标签 '{args.tag}'")
        elif args.date:
            y, mo = args.date.split('-')
            r = m.search_by_date(int(y), int(mo))
            print(r if r else f"未找到 {args.date} 的记录")
        elif args.keyword:
            results = m.search_keyword(args.keyword)
            if results:
                for r in results:
                    print(f"📄 {r['file']}\n   {r['preview']}\n")
            else:
                print(f"未找到包含 '{args.keyword}' 的记录")
    
    elif args.cmd == 'recent':
        print(m.get_recent(args.limit))
    
    elif args.cmd == 'tags':
        tags = m.list_tags()
        print("📌 标签列表:")
        for t in tags:
            print(f"   #{t}")
    
    elif args.cmd == 'stats':
        s = m.stats()
        print(f"📊 统计\n   对话文件: {s['conversations']}\n   标签: {s['tags']}\n   知识库: {s['knowledge']}")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
