#!/usr/bin/env python3
"""
AI Memory System - 核心记忆管理器
优化后的路径结构：data/conversations, data/tags, data/knowledge_base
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
            # 从 src/ 目录向上一级找到项目根目录
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        self.base_dir = Path(base_dir)
        self.data_dir = self.base_dir / "data"
        self.conversations_dir = self.data_dir / "conversations"
        self.tags_dir = self.data_dir / "tags"
        self.knowledge_dir = self.data_dir / "knowledge_base"
        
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
        """
        now = datetime.now()
        year_month = now.strftime("%Y-%m")
        conv_file = self.conversations_dir / f"{year_month}.md"
        
        entry = self._format_entry(now, title, user_message, ai_response, tags, key_points)
        self._append_to_file(conv_file, entry, year_month)
        
        if tags:
            self._update_tags(tags, title, now, conv_file)
        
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
        date_str = ts.strftime("%Y-%m-%d")
        time_str = ts.strftime("%H:%M")
        ai_summary = ai_resp[:300] + "..." if len(ai_resp) > 300 else ai_resp
        tags_str = " ".join([f"#{tag}" for tag in tags]) if tags else ""
        kp_str = "\n".join([f"- {p}" for p in key_points]) if key_points else "- (无)"
        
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
            
            date_str = ts.strftime("%Y-%m-%d %H:%M")
            rel_path = conv_file.relative_to(self.base_dir)
            link = f"- [{date_str}] [{title}]({rel_path})\n"
            
            with open(tag_file, 'a', encoding='utf-8') as f:
                f.write(link)
    
    def search_by_tag(self, tag: str) -> Optional[str]:
        tag_file = self.tags_dir / f"{tag}.md"
        return tag_file.read_text(encoding='utf-8') if tag_file.exists() else None
    
    def search_by_date(self, year: int, month: int) -> Optional[str]:
        conv_file = self.conversations_dir / f"{year}-{month:02d}.md"
        return conv_file.read_text(encoding='utf-8') if conv_file.exists() else None
    
    def search_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        results = []
        for f in self.conversations_dir.glob("*.md"):
            content = f.read_text(encoding='utf-8')
            if keyword.lower() in content.lower():
                idx = content.lower().find(keyword.lower())
                start, end = max(0, idx - 100), min(len(content), idx + len(keyword) + 100)
                preview = ("..." if start > 0 else "") + content[start:end] + ("..." if end < len(content) else "")
                results.append({'file': f.name, 'path': str(f), 'preview': preview})
        return results
    
    def get_recent(self, limit: int = 5) -> str:
        files = sorted(self.conversations_dir.glob("*.md"), reverse=True)
        if not files:
            return "暂无对话记录"
        content = files[0].read_text(encoding='utf-8')
        sections = re.findall(r'## .*?(?=\n## |\Z)', content, re.DOTALL)
        return "\n".join(sections[-limit:])
    
    def list_tags(self) -> List[str]:
        return [f.stem for f in self.tags_dir.glob("*.md")]
    
    def stats(self) -> Dict[str, Any]:
        return {
            'conversations': len(list(self.conversations_dir.glob("*.md"))),
            'tags': len(list(self.tags_dir.glob("*.md"))),
            'knowledge': len(list(self.knowledge_dir.glob("*.md")))
        }
    
    def _git_commit(self, message: str):
        try:
            if not (self.base_dir / ".git").exists():
                subprocess.run(["git", "init"], cwd=self.base_dir, capture_output=True)
                subprocess.run(["git", "config", "user.name", "AI Memory"], cwd=self.base_dir, capture_output=True)
                subprocess.run(["git", "config", "user.email", "ai@local"], cwd=self.base_dir, capture_output=True)
            subprocess.run(["git", "add", "."], cwd=self.base_dir, capture_output=True)
            subprocess.run(["git", "commit", "-m", message], cwd=self.base_dir, capture_output=True)
        except Exception:
            pass


# 便捷函数
_manager = None

def get_manager() -> MemoryManager:
    global _manager
    if _manager is None:
        _manager = MemoryManager()
    return _manager

def save(title: str, user_msg: str, ai_resp: str, tags: List[str] = None, key_points: List[str] = None) -> str:
    return get_manager().save_memory(title, user_msg, ai_resp, tags, key_points)


if __name__ == "__main__":
    m = MemoryManager()
    print("✓ Memory Manager initialized")
    print(f"📊 Stats: {m.stats()}")
