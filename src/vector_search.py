#!/usr/bin/env python3
"""
向量语义搜索模块（可选）

需要安装: pip install chromadb
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import re

try:
    import chromadb
    from chromadb.config import Settings
    HAS_CHROMADB = True
except ImportError:
    HAS_CHROMADB = False


class VectorSearch:
    """基于 ChromaDB 的语义搜索"""
    
    def __init__(self, base_dir: str):
        if not HAS_CHROMADB:
            raise ImportError("需要安装 chromadb: pip install chromadb")
        
        self.base_dir = Path(base_dir)
        db_path = self.base_dir / "chroma_db"
        db_path.mkdir(exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=str(db_path),
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection("memories")
    
    def index(self, conv_id: str, title: str, user_msg: str, ai_resp: str, tags: List[str] = None):
        """索引一条对话"""
        text = f"{title}\n\nUser: {user_msg}\n\nAI: {ai_resp}"
        meta = {
            "title": title,
            "tags": ",".join(tags) if tags else "",
            "time": datetime.now().isoformat()
        }
        self.collection.add(documents=[text], metadatas=[meta], ids=[conv_id])
    
    def search(self, query: str, n: int = 5, tag_filter: str = None) -> List[Dict]:
        """语义搜索"""
        where = {"tags": {"$contains": tag_filter}} if tag_filter else None
        results = self.collection.query(query_texts=[query], n_results=n, where=where)
        
        out = []
        for i, doc_id in enumerate(results['ids'][0]):
            out.append({
                'id': doc_id,
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i]
            })
        return out
    
    def sync_from_md(self, conversations_dir: Path):
        """从 MD 文件同步到向量库"""
        pattern = r'## (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) \| (.+?)\n\*\*Tags:\*\* (.+?)\n\n\*\*User:\*\* (.+?)\n\n\*\*AI:\*\* (.+?)\n'
        
        count = 0
        for md_file in conversations_dir.glob("*.md"):
            content = md_file.read_text(encoding='utf-8')
            for m in re.finditer(pattern, content, re.DOTALL):
                ts, title, tags_str, user, ai = m.groups()
                conv_id = f"{md_file.stem}_{ts.replace(' ', '_').replace(':', '-')}"
                tags = [t.strip('#').strip() for t in tags_str.split()]
                self.index(conv_id, title.strip(), user.strip(), ai.strip(), tags)
                count += 1
        
        print(f"✓ 同步了 {count} 条记录")
    
    def stats(self) -> Dict:
        return {'total': self.collection.count()}


if __name__ == "__main__":
    if not HAS_CHROMADB:
        print("⚠ ChromaDB 未安装。运行: pip install chromadb")
    else:
        base = Path(__file__).parent
        vs = VectorSearch(str(base))
        vs.sync_from_md(base / "conversations")
        print(f"📊 向量库: {vs.stats()}")
