"""
utils/display.py — Display Engine
"""

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax
import re

class DisplayEngine:
    def __init__(self, console: Console):
        self.console = console
      
    def show_ai_response(self, response: str):
        """Render AI response beautifully"""
        if "```" in response:
            self._render_with_code(response)
        else:
            try:
                self.console.print(Markdown(response))
            except:
                self.console.print(response)
      
    def _render_with_code(self, text: str):
        """Render text with code blocks highlighted"""
        parts = re.split(r'```(\w*)\n?(.*?)```', text, flags=re.DOTALL)
        i = 0
        while i < len(parts):
            if i % 4 == 0:
                if parts[i].strip():
                    try:
                        self.console.print(Markdown(parts[i]))
                    except:
                        self.console.print(parts[i])
            elif i % 4 == 1:
                lang = parts[i] or "text"
                i += 1
                code = parts[i] if i < len(parts) else ""
                if code.strip():
                    syntax = Syntax(code.strip(), lang, theme="monokai", line_numbers=True)
                    self.console.print(Panel(syntax, border_style="dim cyan", padding=(0, 1)))
                i += 1
                continue
            i += 1