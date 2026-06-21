"""
core/cli.py — Main CLI Interface
This is the heart of Rahul-CLI
"""

import os
import sys
import asyncio
import json
import time
import platform
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.syntax import Syntax
from rich.markdown import Markdown
from rich.columns import Columns
from rich.align import Align
from rich import box
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.styles import Style as PTStyle

from core.router import AIRouter
from core.memory import MemoryEngine
from core.agent import AgentEngine
from core.commands import CommandHandler
from core.self_improve import SelfImproveEngine
from utils.display import DisplayEngine
from utils.logger import Logger
from utils.file_ops import FileOps

# ── CONFIG PATHS ──────────────────────────────────────────
HOME = Path.home()
RAHUL_DIR = HOME / ".rahul-cli"
CONFIG_FILE = RAHUL_DIR / "config.json"
HISTORY_FILE = RAHUL_DIR / ".history"
SESSION_DIR = RAHUL_DIR / "sessions"
LOG_DIR = RAHUL_DIR / "logs"

# Create all directories
for d in [RAHUL_DIR, SESSION_DIR, LOG_DIR,
          RAHUL_DIR/"agents", RAHUL_DIR/"improvements",
          RAHUL_DIR/"targets", RAHUL_DIR/"plugins"]:
    d.mkdir(parents=True, exist_ok=True)

console = Console()

# ── BANNER ───────────────────────────────────────────────
BANNER = """
[bold red]
██████╗  █████╗ ██╗  ██╗██╗   ██╗██╗     
██╔══██╗██╔══██╗██║  ██║██║   ██║██║     
██████╔╝███████║███████║██║   ██║██║     
██╔══██╗██╔══██║██╔══██║██║   ██║██║     
██║  ██║██║  ██║██║  ██║╚██████╔╝███████╗
╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
[/bold red]"""

BANNER_SUB = """[bold cyan]  ╔══════════════════════════════════════════════════════╗
  ║  v2.0  │  Bug Bounty Intelligence Agent             ║
  ║  Autonomous │ Multi-Provider │ Self-Improving        ║
  ║  github.com/devrahulmaida-sketch/Rahul-cli           ║
  ╚══════════════════════════════════════════════════════╝[/bold cyan]"""

# ── PROMPT STYLE ─────────────────────────────────────────
PROMPT_STYLE = PTStyle.from_dict({
    'prompt': 'bold ansired',
    'completion-menu.completion': 'bg:#1a1a2e #ffffff',
    'completion-menu.completion.current': 'bg:#e94560 #ffffff bold',
})

# ── THEMES ───────────────────────────────────────────────
THEMES = {
    "default": {"primary": "red", "accent": "cyan"},
    "cyber": {"primary": "bright_magenta", "accent": "bright_cyan"},
    "hacker": {"primary": "green", "accent": "yellow"},
    "dark": {"primary": "white", "accent": "blue"},
}

# ── ALL COMMANDS FOR AUTOCOMPLETE ────────────────────────
ALL_COMMANDS = [
    '/api', '/model', '/switch', '/agent', '/file', '/sys',
    '/recon', '/scan', '/fuzz', '/payload', '/report', '/scope',
    '/burp', '/nuclei', '/chain', '/cvss', '/poc', '/bypass',
    '/wordlist', '/subdomain', '/js', '/api-fuzz', '/403bypass',
    '/sqli', '/xss', '/ssrf', '/idor', '/lfi', '/rce', '/xxe',
    '/ssti', '/oauth', '/jwt', '/cors', '/open-redirect', '/race',
    '/mem', '/context', '/config', '/theme', '/lang', '/verbose',
    '/help', '/tutorial', '/about', '/exit', '/clear', '/parallel',
    '/history', '/improve', '/update', '/status', '/ping',
]

class RahulCLI:
    """Main CLI class — orchestrates everything"""
      
    def __init__(self):
        self.console = console
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.running = True
        self.agent_mode = False
        self.theme = "default"
        self.verbose = True
          
        # Initialize all engines
        self.logger = Logger(LOG_DIR)
        self.memory = MemoryEngine(RAHUL_DIR)
        self.router = AIRouter(RAHUL_DIR)
        self.agent = AgentEngine(self.router, self.memory, RAHUL_DIR)
        self.display = DisplayEngine(console)
        self.file_ops = FileOps(RAHUL_DIR)
        self.commands = CommandHandler(
            self.router, self.memory, self.agent,
            self.display, self.file_ops, RAHUL_DIR, self
        )
        self.improver = SelfImproveEngine(RAHUL_DIR, self.router)
          
        # Prompt session with history
        self.prompt_session = PromptSession(
            history=FileHistory(str(HISTORY_FILE)),
            auto_suggest=AutoSuggestFromHistory(),
            completer=WordCompleter(ALL_COMMANDS, ignore_case=True),
            style=PROMPT_STYLE,
            mouse_support=False,
        )
          
        # Session tracking
        self.session_log = []
        self.start_time = time.time()
        self.last_command = ""
      
    def show_banner(self):
        """Display the startup banner"""
        self.console.clear()
        self.console.print(BANNER)
        self.console.print(BANNER_SUB)
        self.console.print()
          
        # Status line
        provider = self.router.get_active_provider_name()
        model = self.router.get_active_model_name()
        api_count = self.router.get_api_count()
        mem_count = self.memory.get_count()
          
        status = Table.grid(padding=1)
        status.add_column(style="bold green")
        status.add_column(style="bold yellow")
        status.add_column(style="bold cyan")
        status.add_column(style="bold magenta")
          
        status.add_row(
            f"🔌 {provider}:{model}",
            f"🔑 APIs: {api_count}",
            f"💾 Memories: {mem_count}",
            f"📅 {datetime.now().strftime('%d %b %Y')}",
        )
          
        panel = Panel(
            status,
            title="[bold red]⚡ RAHUL-CLI ACTIVE[/bold red]",
            border_style="red",
            padding=(0, 1),
        )
        self.console.print(panel)
        self.console.print()
          
        # First run check
        if not self.memory.get("setup_done"):
            self._first_run_setup()
        else:
            self.console.print(
                "[dim]Type [bold cyan]/help[/bold cyan] for commands | "
                "[bold cyan]/agent start[/bold cyan] for autonomous mode | "
                "[bold cyan]Rahul[/bold cyan] is ready! 🎯[/dim]\n"
            )
      
    def _first_run_setup(self):
        """First time setup wizard"""
        self.console.print(Panel(
            "[bold yellow]👋 Welcome to Rahul-CLI! First time setup:[/bold yellow]\n\n"
            "[cyan]1.[/cyan] Add your first free API key\n"
            "[cyan]2.[/cyan] Recommended: [bold]Groq[/bold] (100% free, fastest)\n"
            "   Get key: https://console.groq.com\n\n"
            "[cyan]3.[/cyan] Also try: [bold]Gemini[/bold] (free tier)\n"
            "   Get key: https://aistudio.google.com\n\n"
            "[dim]Run: [bold cyan]/api add groq YOUR_KEY[/bold cyan][/dim]",
            title="[bold red]🚀 FIRST RUN SETUP[/bold red]",
            border_style="yellow"
        ))
      
    def show_status_bar(self):
        """Show enhanced status bar with quota information"""
        provider = self.router.get_active_provider_name()
        model = self.router.get_active_model_name()
        auto_rotate = "ON ✓" if self.router.auto_rotate else "OFF ✗"
        scope = self.commands.scope_manager.get_current() or "None"
        mem_count = self.memory.get_count()
        
        # Quota information
        quota_used = self.router.quota_usage.get(provider, 0)
        quota_limit = self.router.quota_limit.get(provider, 100)
        quota_percent = min(int((quota_used / quota_limit) * 100), 100) if quota_limit > 0 else 0
        reset_time = self.router.quota_reset.get(provider, "N/A")
        
        # Color coding for quota
        if quota_percent < 50:
            quota_color = "green"
        elif quota_percent < 80:
            quota_color = "yellow"
        else:
            quota_color = "red"
          
        self.console.print()
        status_table = Table.grid(padding=(0, 2))
        status_table.add_column(style="dim")
        status_table.add_column(style="dim")
        status_table.add_column(style="dim")
        status_table.add_column(style="dim")
        status_table.add_column(style="dim")
        status_table.add_column(style="dim")
          
        status_table.add_row(
            f"🤖 [bold]Rahul-CLI[/bold]",
            f"🔌 [cyan]{provider}[/cyan]:[yellow]{model[:22]}[/yellow]",
            f"⚡ [green]{auto_rotate}[/green]",
            f"🎯 [magenta]{scope}[/magenta]",
            f"💾 {mem_count} mem",
            f"📊 Quota: [{quota_color}]{quota_used}/{quota_limit} ({quota_percent}%)[/{quota_color}]"
        )
        
        # Second row for reset time
        status_table2 = Table.grid(padding=(0, 2))
        status_table2.add_column(style="dim")
        status_table2.add_row(f"🕒 Quota resets: [cyan]{reset_time}[/cyan]")
          
        panel = Panel(
            status_table,
            border_style="dim",
            padding=(0, 1),
            box=box.ROUNDED
        )
        self.console.print(panel)
      
    def get_prompt(self):
        """Get the input prompt string"""
        provider = self.router.get_active_provider_name()
        agent_indicator = " [AGENT]" if self.agent_mode else ""
        return f"\n[Rahul{agent_indicator}:{provider}]▶ "
      
    async def process_input(self, user_input: str):
        """Process user input — route to commands or AI"""
        user_input = user_input.strip()
          
        if not user_input:
            return
          
        # Log to session
        self.session_log.append({
            "time": datetime.now().isoformat(),
            "input": user_input,
            "provider": self.router.get_active_provider_name()
        })
          
        # Handle built-in shortcuts
        if user_input.lower() in ['exit', 'quit', 'bye', '/exit']:
            await self._graceful_exit()
            return
          
        if user_input.lower() in ['clear', '/clear']:
            self.console.clear()
            self.show_banner()
            return
          
        # Route to command handler or AI
        if user_input.startswith('/'):
            await self.commands.handle(user_input)
        else:
            # AI conversation with auto-rotation
            await self._ai_chat(user_input)
          
        self.show_status_bar()
      
    async def _ai_chat(self, message: str):
        """Send message to AI with auto-rotation on failure"""
        enhanced = self.memory.enhance_with_context(message)
          
        spinner_text = "[bold cyan]🤖 Thinking...[/bold cyan]"
        if self.verbose:
            spinner_text = f"[bold cyan]🤖 {self.router.active_provider} thinking...[/bold cyan]"
          
        with self.console.status(spinner_text, spinner="dots"):
            response = await self.router.chat(enhanced)
          
        if response:
            self.display.show_ai_response(response)
            self.memory.auto_extract_and_save(message, response)
            self.last_command = message
        else:
            self.console.print(
                "[bold red]✗ All providers failed. "
                "Check /api list and add more API keys.[/bold red]"
            )
      
    async def _graceful_exit(self):
        """Clean exit with session save"""
        self.console.print("\n[bold yellow]💾 Saving session...[/bold yellow]")
          
        # Save session
        session_data = {
            "session_id": self.session_id,
            "start_time": datetime.fromtimestamp(self.start_time).isoformat(),
            "end_time": datetime.now().isoformat(),
            "duration_minutes": round((time.time() - self.start_time) / 60, 2),
            "messages_count": len(self.session_log),
            "providers_used": list(set(
                log["provider"] for log in self.session_log
            )),
            "log": self.session_log,
        }
          
        session_file = SESSION_DIR / f"session_{self.session_id}.json"
        with open(session_file, 'w') as f:
            json.dump(session_data, f, indent=2)
          
        self.console.print(Panel(
            f"[green]✓ Session saved: {session_file.name}[/green]\n"
            f"[cyan]Duration: {session_data['duration_minutes']} minutes[/cyan]\n"
            f"[yellow]Messages: {session_data['messages_count']}[/yellow]\n\n"
            "[bold red]Happy Hacking! 🎯 — Rahul-CLI[/bold red]",
            title="[bold]👋 GOODBYE[/bold]",
            border_style="red"
        ))
          
        self.running = False
      
    def start(self):
        """Start the CLI — main loop"""
        self.show_banner()
          
        # Check for updates silently
        asyncio.run(self._run_main_loop())
      
    async def _run_main_loop(self):
        """Async main loop"""
          
        # Background: check provider health
        asyncio.create_task(self.router.health_check_all())
          
        while self.running:
            try:
                user_input = await asyncio.to_thread(
                    self.prompt_session.prompt,
                    self.get_prompt(),
                )
                  
                if user_input:
                    await self.process_input(user_input)
                      
            except KeyboardInterrupt:
                self.console.print(
                    "\n[yellow]Press Ctrl+C again to exit or type /exit[/yellow]"
                )
            except EOFError:
                await self._graceful_exit()
                break
            except Exception as e:
                self.console.print(f"[bold red]Error: {e}[/bold red]")
                self.logger.error(f"Main loop error: {e}")