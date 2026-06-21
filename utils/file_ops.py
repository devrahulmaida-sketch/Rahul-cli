"""
utils/file_ops.py — File Operations
"""

import os
import fnmatch
from pathlib import Path
from rich.console import Console
from rich.tree import Tree
from rich.prompt import Prompt

console = Console()

class FileOps:
    def __init__(self, rahul_dir: Path):
        self.rahul_dir = rahul_dir
      
    def read_file(self, path: str) -> str:
        try:
            return Path(path).read_text(encoding='utf-8', errors='replace')
        except Exception as e:
            console.print(f"[red]Cannot read {path}: {e}[/red]")
            return ""
      
    def write_file(self, path: str, content: str) -> bool:
        try:
            p = Path(path)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding='utf-8')
            console.print(f"[green]✓ Written: {path}[/green]")
            return True
        except Exception as e:
            console.print(f"[red]✗ Write failed: {e}[/red]")
            return False
      
    def delete_file(self, path: str) -> bool:
        try:
            Path(path).unlink()
            console.print(f"[green]✓ Deleted: {path}[/green]")
            return True
        except Exception as e:
            console.print(f"[red]✗ Delete failed: {e}[/red]")
            return False
      
    def search_files(self, pattern: str, directory: str) -> list:
        results = []
        try:
            for root, dirs, files in os.walk(directory):
                dirs[:] = [d for d in dirs if not d.startswith('.')]
                for file in files:
                    if fnmatch.fnmatch(file, f"*{pattern}*"):
                        results.append(os.path.join(root, file))
        except:
            pass
        return results
      
    def show_tree(self, directory: str = "."):
        try:
            tree = Tree(f"[bold cyan]📁 {directory}[/bold cyan]", guide_style="dim")
            self._build_tree(tree, Path(directory), max_depth=3)
            console.print(tree)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
      
    def _build_tree(self, tree, path: Path, depth=0, max_depth=3):
        if depth >= max_depth:
            return
        try:
            entries = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))
            for entry in entries[:20]:
                if entry.name.startswith('.'):
                    continue
                if entry.is_dir():
                    branch = tree.add(f"📁 [cyan]{entry.name}[/cyan]")
                    self._build_tree(branch, entry, depth+1, max_depth)
                else:
                    tree.add(f"📄 {entry.name}")
        except PermissionError:
            pass
      
    async def interactive_edit(self, path: str, router):
        content = self.read_file(path)
        if not content:
            console.print(f"[yellow]File empty or not found: {path}[/yellow]")
            return
        console.print(f"[cyan]File loaded: {path}[/cyan]")
        instruction = Prompt.ask("[cyan]What changes to make?[/cyan]")
        prompt = f"Edit this file:\nFILE: {path}\nINSTRUCTION: {instruction}\nCURRENT: {content[:2000]}"
        new_content = await router.chat(prompt)
        if new_content:
            self.write_file(path, new_content)