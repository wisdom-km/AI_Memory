#!/usr/bin/env python3
"""AI Memory CLI - 命令行工具"""

import argparse
import sys
from pathlib import Path

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent))
from memory_manager import MemoryManager


def main():
    parser = argparse.ArgumentParser(description="AI Memory System CLI")
    subparsers = parser.add_subparsers(dest='cmd')
    
    # save
    save_p = subparsers.add_parser('save', help='保存对话')
    save_p.add_argument('title')
    save_p.add_argument('user_msg')
    save_p.add_argument('ai_resp')
    save_p.add_argument('--tags', default='')
    save_p.add_argument('--key-points', default='')
    
    # search
    search_p = subparsers.add_parser('search', help='搜索')
    search_p.add_argument('--tag')
    search_p.add_argument('--date')
    search_p.add_argument('--keyword')
    
    # others
    recent_p = subparsers.add_parser('recent', help='最近对话')
    recent_p.add_argument('--limit', type=int, default=5)
    subparsers.add_parser('tags', help='所有标签')
    subparsers.add_parser('stats', help='统计')
    
    args = parser.parse_args()
    m = MemoryManager()
    
    if args.cmd == 'save':
        tags = [t.strip() for t in args.tags.split(',') if t.strip()]
        kp = [k.strip() for k in args.key_points.split(',') if k.strip()]
        path = m.save_memory(args.title, args.user_msg, args.ai_resp, tags, kp)
        print(f"✓ 已保存到 {path}")
    
    elif args.cmd == 'search':
        if args.tag:
            print(m.search_by_tag(args.tag) or f"未找到标签 '{args.tag}'")
        elif args.date:
            y, mo = args.date.split('-')
            print(m.search_by_date(int(y), int(mo)) or f"未找到 {args.date}")
        elif args.keyword:
            for r in m.search_keyword(args.keyword):
                print(f"📄 {r['file']}\n   {r['preview']}\n")
    
    elif args.cmd == 'recent':
        print(m.get_recent(args.limit))
    
    elif args.cmd == 'tags':
        for t in m.list_tags():
            print(f"   #{t}")
    
    elif args.cmd == 'stats':
        s = m.stats()
        print(f"📊 对话: {s['conversations']}, 标签: {s['tags']}, 知识库: {s['knowledge']}")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
