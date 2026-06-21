"""
core/memory.py — Persistent Memory Engine
Remembers everything across sessions
"""

import json
import re
from pathlib import Path
from datetime import datetime
from typing import Any, Optional, Dict

from rich.console import Console
from rich.table import Table
from rich import box

console = Console()

class MemoryEngine:
    """Persistent memory that survives across sessions"""
      
    def __init__(self, rahul_dir: Path):
        self.memory_file = rahul_dir / "memory.json"
        self.data: Dict[str, Any] = self._load()
      
    def _load(self) -> Dict:
        if self.memory_file.exists():
            try:
                with open(self.memory_file) as f:
                    return json.load(f)
            except:
                return {}
        return {}
      
    def _save(self):
        with open(self.memory_file, 'w') as f:
            json.dump(self.data, f, indent=2)
      
    def save(self, key: str, value: Any):
        """Save a value to memory"""
        self.data[key] = {
            "value": value,
            "saved_at": datetime.now().isoformat(),
            "type": type(value).__name__
        }
        self._save()
      
    def get(self, key: str) -> Optional[Any]:
        """Get a value from memory"""
        if key in self.data:
            return self.data[key]["value"]
        return None
      
    def get_count(self) -> int:
        return len(self.data)
      
    def show_all(self):
        """Display all memory items"""
        if not self.data:
            console.print("[yellow]Memory is empty[/yellow]")
            return
          
        table = Table(
            title="💾 Rahul-CLI Memory",
            box=box.ROUNDED,
            border_style="cyan"
        )
        table.add_column("Key", style="bold cyan", width=25)
        table.add_column("Value", style="white", width=40)
        table.add_column("Saved", style="dim", width=20)
          
        for key, data in self.data.items():
            val = str(data["value"])[:40]
            saved = data.get("saved_at", "")[:16]
            table.add_row(key, val, saved)
          
        console.print(table)
      
    def clear_all(self):
        """Clear all memory"""
        self.data = {}
        self._save()
      
    def export(self, path: str):
        """Export memory to file"""
        with open(path, 'w') as f:
            json.dump(self.data, f, indent=2)
      
    def enhance_with_context(self, message: str) -> str:
        """Add relevant context from memory to message"""
        context_parts = []
          
        # Add current scope if set
        scope = self.get("current_scope")
        if scope:
            context_parts.append(f"[Current target scope: {scope}]")
          
        # Add recent target info if message mentions domain-like patterns
        domain_pattern = r'\b[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'
        domains = re.findall(domain_pattern, message)
          
        for domain in domains[:2]:
            target_key = f"target_{domain}"
            for key in self.data:
                if key.startswith(f"target_{domain}"):
                    val = self.data[key]["value"]
                    context_parts.append(f"[Previous work on {domain}: {val}]")
                    break
          
        if context_parts:
            context = " ".join(context_parts)
            return f"{message}\n\n{context}"
          
        return message
      
    def auto_extract_and_save(self, user_msg: str, ai_response: str):
        """Automatically extract and save useful information"""
          
        # Extract domains/targets
        domain_pattern = r'\b([a-zA-Z0-9.-]+\.(?:com|io|net|org|gov|edu))\b'
        domains = re.findall(domain_pattern, user_msg)
        if domains:
            self.save("last_target", domains[0])
          
        # Extract vulnerability info
        vuln_keywords = [
            "sqli", "xss", "ssrf", "idor", "rce", "lfi", 
            "xxe", "ssti", "csrf", "cors"
        ]
        found_vulns = [k for k in vuln_keywords if k in user_msg.lower()]
        if found_vulns:
            self.save(
                f"last_vuln_research",
                f"{', '.join(found_vulns)} — {datetime.now().strftime('%Y-%m-%d')}"
            )