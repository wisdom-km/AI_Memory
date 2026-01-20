#!/usr/bin/env python3
"""
AI Memory System - 核心记忆管理器

特点：用户主动选择何时保存记忆（非自动保存）
"""

import os
import re
import yaml
import subprocess
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Any


class MemoryManager:
    """管理 AI 对话记忆，存储为 Markdown 文件"""
    
    def __init__(self, base_dir: str = None):
        if base_dir is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.base_dir = Path(base_dir)
        self.conversations_dir = self.base_dir / "conversations"
        self.tags_dir = self.base_dir / "tags"
        self.knowledge_dir = self.base_dir / "knowledge_base"
        
        # 加载配置
        config_path = self.base_dir / "config.yaml"
        self.config = {}
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f) or {}
        
        # 确保目录存在
        for d in [self.conversations_dir, self.tags_dir, self.knowledge_dir]:
            d.mkdir(parents=True, exist_ok=True)
    
    def save_memory(
        self,
        title: str,
        user_message: str,
        ai_response: str,
        tags: List[str] = None,
        key_points: List[str] = None
    ) -> str:
        """
        【用户主动调用】保存一条对话记忆
        
        Args:
            title: 对话标题
            user_message: 用户消息
            ai_response: AI 回复
            tags: 标签列表
            key_points: 关键要点
            
        Returns:
            保存的文件路径
        """
        now = datetime.now()
        year_month = now.strftime("%Y-%m")
        conv_file = self.conversations_dir / f"{year_month}.md"
        
        # 格式化记录
        entry = self._format_entry(now, title, user_message, ai_response, tags, key_points)
        
        # 写入文件
        self._append_to_file(conv_file, entry, year_month)
        
        # 更新标签索引
        if tags:
            self._update_tags(tags, title, now, conv_file)
        
        # Git 提交
        if self.config.get('memory', {}).get('auto_git_commit', True):
            self._git_commit(f"📝 Save: {title}")
        
        return str(conv_file)
    
    def _format_entry(
        self,
        ts: datetime,
        title: str,
        user_msg: str,
        ai_resp: str,
        tags: List[str] = None,
        key_points: List[str] = None
    ) -> str:
        """格式化对话记录"""
        date_str = ts.strftime("%Y-%m-%d")
        time_str = ts.strftime("%H:%M")
        
        # AI 回复摘要（最多 300 字符）
        ai_summary = ai_resp[:300] + "..." if len(ai_resp) > 300 else ai_resp
        
        tags_str = " ".join([f"#{tag}" for tag in tags]) if tags else ""
        
        kp_str = ""
        if key_points:
            kp_str = "\n".join([f"- {p}" for p in key_points])
        else:
            kp_str = "- (无)"
        
        return f"""
## {date_str} {time_str} | {title}
**Tags:** {tags_str}

**User:** {user_msg}

**AI:** {ai_summary}

**Key Points:**
{kp_str}

---
"""
    
    def _append_to_file(self, file_path: Path, content: str, year_month: str):
        """追加内容到文件"""
        if not file_path.exists():
            year, month = year_month.split("-")
            month_name = datetime.strptime(month, "%m").strftime("%B")
            header = f"""---
month: {month}
year: {year}
---

# Conversations - {month_name} {year}

"""
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(header)
        
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(content)
    
    def _update_tags(self, tags: List[str], title: str, ts: datetime, conv_file: Path):
        """更新标签索引"""
        for tag in tags:
            tag_file = self.tags_dir / f"{tag}.md"
            
            if not tag_file.exists():
                now_str = datetime.now().strftime("%Y-%m-%d")
                header = f"""---
tag: {tag}
created: {now_str}
---

# #{tag}

## Related Conversations

"""
                with open(tag_file, 'w', encoding='utf-8') as f:
                    f.write(header)
            
            # 添加链接
            date_str = ts.strftime("%Y-%m-%d %H:%M")
            rel_path = conv_file.relative_to(self.base_dir)
            link = f"- [{date_str}] [{title}]({rel_path})\n"
            
            with open(tag_file, 'a', encoding='utf-8') as f:
                f.write(link)
    
    def search_by_tag(self, tag: str) -> Optional[str]:
        """按标签搜索"""
        tag_file = self.tags_dir / f"{tag}.md"
        if tag_file.exists():
            return tag_file.read_text(encoding='utf-8')
        return None
    
    def search_by_date(self, year: int, month: int) -> Optional[str]:
        """按日期搜索"""
        conv_file = self.conversations_dir / f"{year}-{month:02d}.md"
        if conv_file.exists():
            return conv_file.read_text(encoding='utf-8')
        return None
    
    def search_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """关键词搜索"""
        results = []
        for f in self.conversations_dir.glob("*.md"):
            content = f.read_text(encoding='utf-8')
            if keyword.lower() in content.lower():
                # 获取上下文预览
                idx = content.lower().find(keyword.lower())
                start = max(0, idx - 100)
                end = min(len(content), idx + len(keyword) + 100)
                preview = content[start:end]
                if start > 0:
                    preview = "..." + preview
                if end < len(content):
                    preview = preview + "..."
                
                results.append({
                    'file': f.name,
                    'path': str(f),
                    'preview': preview
                })
        return results
    
    def get_recent(self, limit: int = 5) -> str:
        """获取最近的对话"""
        files = sorted(self.conversations_dir.glob("*.md"), reverse=True)
        if not files:
            return "暂无对话记录"
        
        content = files[0].read_text(encoding='utf-8')
        sections = re.findall(r'## .*?(?=\n## |\Z)', content, re.DOTALL)
        return "\n".join(sections[-limit:])
    
    def list_tags(self) -> List[str]:
        """列出所有标签"""
        return [f.stem for f in self.tags_dir.glob("*.md")]
    
    def stats(self) -> Dict[str, Any]:
        """统计信息"""
        return {
            'conversations': len(list(self.conversations_dir.glob("*.md"))),
            'tags': len(list(self.tags_dir.glob("*.md"))),
            'knowledge': len(list(self.knowledge_dir.glob("*.md")))
        }
    
    def _git_commit(self, message: str):
        """Git 提交"""
        try:
            if not (self.base_dir / ".git").exists():
                subprocess.run(["git", "init"], cwd=self.base_dir, capture_output=True)
                subprocess.run(
                    ["git", "config", "user.name", "AI Memory"],
                    cwd=self.base_dir, capture_output=True
                )
                subprocess.run(
                    ["git", "config", "user.email", "ai@local"],
                    cwd=self.base_dir, capture_output=True
                )
            
            subprocess.run(["git", "add", "."], cwd=self.base_dir, capture_output=True)
            subprocess.run(["git", "commit", "-m", message], cwd=self.base_dir, capture_output=True)
        except Exception:
            pass


# 便捷函数
_manager = None

def get_manager() -> MemoryManager:
    """获取全局管理器实例"""
    global _manager
    if _manager is None:
        _manager = MemoryManager()
    return _manager

def save(title: str, user_msg: str, ai_resp: str, tags: List[str] = None, key_points: List[str] = None) -> str:
    """快捷保存函数"""
    return get_manager().save_memory(title, user_msg, ai_resp, tags, key_points)

def search(tag: str = None, date: str = None, keyword: str = None):
    """快捷搜索函数"""
    m = get_manager()
    if tag:
        return m.search_by_tag(tag)
    if date:
        y, mo = date.split("-")
        return m.search_by_date(int(y), int(mo))
    if keyword:
        return m.search_keyword(keyword)
    return None


if __name__ == "__main__":
    m = MemoryManager()
    print("✓ Memory Manager initialized")
    print(f"📊 Stats: {m.stats()}")
