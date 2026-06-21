"""
core/commands.py — All /command handlers (ENHANCED + FIXED)
"""

import json
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.syntax import Syntax
from rich import box

console = Console()


class ScopeManager:
    """Manages bug bounty target scope"""
      
    def __init__(self, rahul_dir: Path):
        self.scope_file = rahul_dir / "scope.json"
        self.current_scope = self._load()
      
    def _load(self) -> str:
        if self.scope_file.exists():
            with open(self.scope_file) as f:
                return json.load(f).get("current", "")
        return ""
      
    def set(self, scope: str):
        self.current_scope = scope
        with open(self.scope_file, 'w') as f:
            json.dump({"current": scope, "set_at": datetime.now().isoformat()}, f)
      
    def get_current(self) -> str:
        return self.current_scope


class CommandHandler:
    """Handles all /commands"""
      
    def __init__(self, router, memory, agent, display, file_ops, rahul_dir, cli_instance=None):
        self.router = router
        self.memory = memory
        self.agent = agent
        self.display = display
        self.file_ops = file_ops
        self.rahul_dir = rahul_dir
        self.cli = cli_instance
        self.scope_manager = ScopeManager(rahul_dir)
        self.theme = "default"
      
    async def handle(self, command: str):
        parts = command.strip().split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
          
        # ==================== API & MODEL ====================
        if cmd == "/api":
            await self._handle_api(args)
        elif cmd == "/model":
            await self._handle_model(args)
        elif cmd == "/switch":
            await self._handle_switch(args)
          
        # ==================== AGENT ====================
        elif cmd == "/agent":
            await self._handle_agent(args)
        elif cmd == "/parallel":
            await self._handle_parallel(args)
          
        # ==================== FILE ====================
        elif cmd == "/file":
            await self._handle_file(args)
          
        # ==================== SYSTEM ====================
        elif cmd == "/sys":
            await self._handle_sys(args)
        elif cmd in ["/mem", "/memory"]:
            await self._handle_memory(args)
        elif cmd == "/scope":
            await self._handle_scope(args)
        elif cmd == "/clear":
            console.clear()
        elif cmd == "/exit":
            console.print("[yellow]Use Ctrl+C or type 'exit'[/yellow]")
        elif cmd == "/about":
            self._show_about()
        elif cmd == "/help":
            self._show_help(args)
        elif cmd == "/status":
            await self._show_status()
        elif cmd == "/history":
            self._show_history()
        elif cmd == "/improve":
            await self._handle_improve()
        elif cmd == "/update":
            await self._handle_update()
        elif cmd == "/theme":
            await self._handle_theme(args)
        elif cmd == "/verbose":
            self._toggle_verbose()
        elif cmd == "/ping":
            await self._ping_providers()
        elif cmd == "/export":
            await self._export_session()
        elif cmd == "/quota":
            self._show_quota()
        elif cmd == "/dashboard":
            await self._show_dashboard()
        elif cmd == "/providers":
            self._show_providers()
        elif cmd == "/stats":
            self._show_stats()
        elif cmd == "/lang":
            self._handle_lang(args)
          
        # ==================== BUG BOUNTY ====================
        elif cmd == "/recon":
            await self._bug_bounty_cmd("recon", args)
        elif cmd == "/scan":
            await self._bug_bounty_cmd("scan", args)
        elif cmd == "/fuzz":
            await self._bug_bounty_cmd("fuzz", args)
        elif cmd == "/payload":
            await self._bug_bounty_cmd("payload", args)
        elif cmd == "/report":
            await self._bug_bounty_cmd("report", args)
        elif cmd == "/poc":
            await self._bug_bounty_cmd("poc", args)
        elif cmd == "/cvss":
            await self._bug_bounty_cmd("cvss", args)
        elif cmd == "/chain":
            await self._bug_bounty_cmd("chain", args)
        elif cmd == "/nuclei":
            await self._bug_bounty_cmd("nuclei", args)
          
        # ==================== VULNS ====================
        elif cmd == "/xss":
            await self._bug_bounty_cmd("xss", args)
        elif cmd == "/sqli":
            await self._bug_bounty_cmd("sqli", args)
        elif cmd == "/ssrf":
            await self._bug_bounty_cmd("ssrf", args)
        elif cmd == "/idor":
            await self._bug_bounty_cmd("idor", args)
        elif cmd == "/lfi":
            await self._bug_bounty_cmd("lfi", args)
        elif cmd == "/rce":
            await self._bug_bounty_cmd("rce", args)
        elif cmd == "/xxe":
            await self._bug_bounty_cmd("xxe", args)
        elif cmd == "/ssti":
            await self._bug_bounty_cmd("ssti", args)
        elif cmd == "/jwt":
            await self._bug_bounty_cmd("jwt", args)
        elif cmd == "/cors":
            await self._bug_bounty_cmd("cors", args)
        elif cmd == "/oauth":
            await self._bug_bounty_cmd("oauth", args)
        elif cmd == "/race":
            await self._bug_bounty_cmd("race", args)
        elif cmd == "/bypass":
            await self._bug_bounty_cmd("bypass", args)
        elif cmd == "/403bypass":
            await self._bug_bounty_cmd("403bypass", args)
        elif cmd == "/open-redirect":
            await self._bug_bounty_cmd("open_redirect", args)
        elif cmd in ["/api-fuzz", "/apifuzz"]:
            await self._bug_bounty_cmd("api_fuzz", args)
        elif cmd == "/js":
            await self._bug_bounty_cmd("js_analysis", args)
        elif cmd == "/wordlist":
            await self._bug_bounty_cmd("wordlist", args)
        elif cmd == "/subdomain":
            await self._bug_bounty_cmd("subdomain", args)
          
        else:
            console.print(
                f"[red]✗ Unknown command: {cmd}[/red]\n"
                f"[dim]Type [cyan]/help[/cyan] to see all commands[/dim]"
            )
      
    # ==================== API HANDLER ====================
    async def _handle_api(self, args: str):
        parts = args.strip().split()
        sub = parts[0] if parts else ""
          
        if sub == "add":
            await self._api_add(parts[1:])
        elif sub == "list":
            self._api_list()
        elif sub == "remove":
            self._api_remove(parts[1] if len(parts) > 1 else "")
        elif sub == "test":
            await self._api_test(parts[1] if len(parts) > 1 else "")
        else:
            console.print(Panel(
                "[cyan]/api add[/cyan] [provider] [key]   → Add API key\n"
                "[cyan]/api list[/cyan]                   → Show all APIs\n"
                "[cyan]/api remove[/cyan] [provider]      → Remove API\n"
                "[cyan]/api test[/cyan] [provider]        → Test API",
                title="[bold]API Commands[/bold]",
                border_style="cyan"
            ))
      
    async def _api_add(self, parts: list):
        if len(parts) >= 2:
            provider = parts[0].lower()
            api_key = parts[1]
            self.router.add_provider(provider, api_key)
            console.print(f"[green]✓ {provider} added successfully![/green]")
        else:
            provider = Prompt.ask("[cyan]Provider[/cyan]", default="groq").lower()
            api_key = Prompt.ask("[cyan]API Key[/cyan]", password=True)
            if api_key:
                self.router.add_provider(provider, api_key)
                console.print(f"[green]✓ {provider} added![/green]")
      
    def _api_list(self):
        if not self.router.providers:
            console.print("[yellow]No APIs added yet[/yellow]")
            return
        table = Table(title="🔑 API Providers", box=box.ROUNDED, border_style="cyan")
        table.add_column("Provider", style="bold white")
        table.add_column("Model", style="yellow")
        table.add_column("Status", width=10)
        for name, config in self.router.providers.items():
            status = "[green]✓ Active[/green]" if config.get("status") == "active" else "[yellow]?[/yellow]"
            table.add_row(name, config.get("default_model", "N/A")[:30], status)
        console.print(table)
      
    def _api_remove(self, provider: str):
        if not provider:
            provider = Prompt.ask("Provider to remove")
        if self.router.remove_provider(provider):
            console.print(f"[green]✓ Removed {provider}[/green]")
      
    async def _api_test(self, provider: str = ""):
        if not provider:
            provider = self.router.active_provider
        console.print(f"[cyan]Testing {provider}...[/cyan]")
        try:
            result = await self.router._call_provider(provider, "Say OK", "Reply OK")
            console.print(f"[green]✓ {provider} OK[/green]" if result else f"[red]✗ Failed[/red]")
        except Exception as e:
            console.print(f"[red]✗ Error: {e}[/red]")
      
    # ==================== MODEL HANDLER (FIXED) ====================
    async def _handle_model(self, args: str):
        parts = args.strip().split()
        sub = parts[0].lower() if parts else ""
        if sub in ["list", ""]:
            self._show_all_models()
        elif sub == "set" and len(parts) > 1:
            self.router.active_model = parts[1]
            self.router._save_apis()
            console.print(f"[green]✓ Model set to {parts[1]}[/green]")
        else:
            self._show_all_models()

    def _show_all_models(self):
        if not self.router.providers:
            console.print("[yellow]No providers. Use /api add[/yellow]")
            return
        provider = self.router.active_provider
        if provider not in self.router.providers:
            console.print(f"[red]Provider '{provider}' not found[/red]")
            return
        models = self.router.providers[provider].get("models", [])
        table = Table(title=f"🤖 {provider.upper()} Models", box=box.ROUNDED, border_style="cyan")
        table.add_column("#", width=4)
        table.add_column("Model", style="white")
        table.add_column("Active", width=8)
        for i, m in enumerate(models, 1):
            active = "⚡" if m == self.router.active_model else ""
            table.add_row(str(i), m, active)
        console.print(table)
        console.print(f"\n[dim]Current: [yellow]{self.router.active_model}[/yellow]")
        console.print("[dim]/model set <name> to switch[/dim]")
      
    async def _handle_switch(self, args: str):
        if args and self.router.switch_provider(args.strip()):
            console.print(f"[green]✓ Switched to {args.strip()}[/green]")
        else:
            console.print("[yellow]Usage: /switch <provider>[/yellow]")
      
    # ==================== AGENT ====================
    async def _handle_agent(self, args: str):
        parts = args.strip().split(maxsplit=1)
        sub = parts[0] if parts else ""
        task = parts[1] if len(parts) > 1 else ""
        if sub == "start":
            console.print("[green]🤖 Agent mode activated[/green]")
        elif sub == "task" and task:
            await self.agent.execute_task(task)
        elif sub == "plan" and task:
            await self.agent.create_plan(task)
        else:
            console.print("[cyan]/agent start | /agent task <desc> | /agent plan <goal>[/cyan]")
      
    async def _handle_parallel(self, args: str):
        console.print("[cyan]Enter tasks (empty line to finish):[/cyan]")
        tasks = []
        while True:
            t = input("  → ").strip()
            if not t:
                break
            tasks.append(t)
        if tasks:
            await self.agent.parallel_execute(tasks)
      
    # ==================== FILE ====================
    async def _handle_file(self, args: str):
        parts = args.strip().split(maxsplit=1)
        sub = parts[0] if parts else ""
        path = parts[1] if len(parts) > 1 else ""
        if sub == "read" and path:
            content = self.file_ops.read_file(path)
            if content:
                console.print(Panel(Syntax(content[:2000], "text"), title=path))
        elif sub == "tree":
            self.file_ops.show_tree(path or ".")
        else:
            console.print("[cyan]/file read <path> | /file tree [dir][/cyan]")
      
    # ==================== SYSTEM ====================
    async def _handle_sys(self, args: str):
        sub = args.strip().split()[0] if args.strip() else ""
        if sub == "info":
            await self._show_system_info()
        elif sub == "improve":
            await self._handle_improve()
        else:
            console.print("[cyan]/sys info | /sys improve | /sys update[/cyan]")
      
    async def _show_system_info(self):
        import psutil, platform
        info = f"""[bold]OS:[/bold] {platform.system()}
[bold]Python:[/bold] {platform.python_version()}
[bold]RAM:[/bold] {psutil.virtual_memory().percent}%
[bold]Providers:[/bold] {len(self.router.providers)}"""
        console.print(Panel(info, title="System Info", border_style="cyan"))
      
    async def _handle_memory(self, args: str):
        parts = args.strip().split(maxsplit=2)
        sub = parts[0] if parts else ""
        if sub == "list":
            self.memory.show_all()
        elif sub == "save" and len(parts) > 2:
            self.memory.save(parts[1], parts[2])
            console.print(f"[green]✓ Saved {parts[1]}[/green]")
        else:
            console.print("[cyan]/mem list | /mem save <key> <value>[/cyan]")
      
    async def _handle_scope(self, args: str):
        if args.strip():
            self.scope_manager.set(args.strip())
            console.print(f"[green]✓ Scope: {args.strip()}[/green]")
        else:
            console.print(f"[cyan]Scope: {self.scope_manager.get_current() or 'None'}[/cyan]")
      
    async def _handle_improve(self):
        from core.self_improve import SelfImproveEngine
        improver = SelfImproveEngine(self.rahul_dir, self.router)
        await improver.analyze_and_improve()
      
    async def _handle_update(self):
        console.print("[yellow]Run: git pull origin main[/yellow]")
      
    async def _handle_theme(self, args: str):
        if args.strip() in ["default", "cyber", "hacker", "dark"]:
            self.theme = args.strip()
            if self.cli:
                self.cli.theme = self.theme
            console.print(f"[green]✓ Theme changed to {args.strip()}[/green]")
        else:
            console.print("[cyan]Themes: default, cyber, hacker, dark[/cyan]")
      
    def _toggle_verbose(self):
        if self.cli:
            self.cli.verbose = not self.cli.verbose
            status = "ON" if self.cli.verbose else "OFF"
            console.print(f"[green]✓ Verbose mode: {status}[/green]")
      
    async def _ping_providers(self):
        console.print("[cyan]Pinging all providers...[/cyan]")
        for name in list(self.router.providers.keys()):
            try:
                result = await self.router._call_provider(name, "ping", "Reply with PONG")
                status = "[green]✓[/green]" if result else "[red]✗[/red]"
                console.print(f"  {name}: {status}")
            except:
                console.print(f"  {name}: [red]✗[/red]")
      
    async def _export_session(self):
        path = self.rahul_dir / f"export_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
        data = {
            "session_id": self.cli.session_id if self.cli else "unknown",
            "providers": list(self.router.providers.keys()),
            "memories": self.memory.get_count()
        }
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        console.print(f"[green]✓ Session exported to {path.name}[/green]")
      
    def _show_quota(self):
        """Show detailed quota information"""
        if not self.router.providers:
            console.print("[yellow]No providers configured[/yellow]")
            return
            
        table = Table(title="📊 Quota Status", box=box.ROUNDED, border_style="cyan")
        table.add_column("Provider", style="bold white")
        table.add_column("Used / Limit", style="yellow")
        table.add_column("Usage", width=12)
        table.add_column("Reset Date", style="cyan")
        
        for name in self.router.providers:
            used = self.router.quota_usage.get(name, 0)
            limit = self.router.quota_limit.get(name, 100)
            reset = self.router.quota_reset.get(name, "N/A")
            percent = min(int((used / limit) * 100), 100) if limit > 0 else 0
            
            if percent < 50:
                bar = f"[green]{'█' * (percent//10)}{'░' * (10 - percent//10)}[/green]"
            elif percent < 80:
                bar = f"[yellow]{'█' * (percent//10)}{'░' * (10 - percent//10)}[/yellow]"
            else:
                bar = f"[red]{'█' * (percent//10)}{'░' * (10 - percent//10)}[/red]"
            
            table.add_row(name, f"{used}/{limit}", bar, reset)
        
        console.print(table)
    
    async def _show_dashboard(self):
        """Show beautiful live dashboard"""
        console.print(Panel("[bold cyan]📊 RAHUL-CLI LIVE DASHBOARD[/bold cyan]", 
                           border_style="cyan"))
        
        self._show_providers()
        self._show_quota()
        
        console.print(f"\n[bold]Memory Items:[/bold] {self.memory.get_count()}")
        console.print(f"[bold]Active Provider:[/bold] {self.router.active_provider}")
        console.print(f"[bold]Current Model:[/bold] {self.router.active_model}")
    
    def _show_providers(self):
        """Show all providers in a nice table"""
        if not self.router.providers:
            console.print("[yellow]No providers added[/yellow]")
            return
            
        table = Table(title="🔌 Connected Providers", box=box.ROUNDED, border_style="cyan")
        table.add_column("Provider", style="bold white")
        table.add_column("Model", style="yellow")
        table.add_column("Status", width=10)
        table.add_column("Requests", style="cyan")
        
        for name, config in self.router.providers.items():
            status = "[green]✓ Active[/green]" if config.get("status") == "active" else "[yellow]?[/yellow]"
            usage = str(config.get("usage_count", 0))
            table.add_row(name, config.get("default_model", "N/A")[:30], status, usage)
        
        console.print(table)
    
    def _show_stats(self):
        """Show usage statistics"""
        console.print(Panel("[bold]📈 Usage Statistics[/bold]", border_style="green"))
        
        total_requests = sum(p.get("usage_count", 0) for p in self.router.providers.values())
        total_errors = sum(p.get("error_count", 0) for p in self.router.providers.values())
        
        console.print(f"[bold]Total Requests:[/bold] {total_requests}")
        console.print(f"[bold]Total Errors:[/bold] {total_errors}")
        console.print(f"[bold]Success Rate:[/bold] {round((total_requests - total_errors) / max(total_requests, 1) * 100, 1)}%")
        console.print(f"[bold]Memory Items:[/bold] {self.memory.get_count()}")
    
    def _handle_lang(self, args: str):
        if args.strip() == "hi":
            console.print("[green]✓ Language set to Hinglish[/green]")
        else:
            console.print("[cyan]Usage: /lang hi[/cyan]")
      
    def _show_about(self):
        console.print(Panel(
            "[bold red]Rahul-CLI v2.0[/bold red]\nElite Bug Bounty Agent\n\n"
            "github.com/devrahulmaida-sketch/Rahul-cli",
            title="About", border_style="red"
        ))
      
    def _show_help(self, specific=""):
        console.print(Panel(
            """[bold cyan]MAIN COMMANDS[/bold cyan]
/api, /model, /switch, /agent, /parallel, /file, /sys
/mem, /scope, /help, /status, /history, /improve, /update
/theme, /verbose, /ping, /export, /clear, /exit, /about

[bold cyan]BUG BOUNTY[/bold cyan]
/recon, /scan, /fuzz, /payload, /report, /poc, /cvss
/xss, /sqli, /ssrf, /idor, /lfi, /rce, /xxe, /ssti
/jwt, /cors, /oauth, /race, /bypass, /403bypass
/wordlist, /subdomain, /js, /nuclei, /chain

[bold cyan]SYSTEM[/bold cyan]
/clear, /exit, /about, /theme, /verbose, /ping, /export""",
            title="[bold red]RAHUL-CLI HELP[/bold red]",
            border_style="red"
        ))
      
    async def _show_status(self):
        table = Table(title="Status", box=box.ROUNDED)
        table.add_column("Component")
        table.add_column("Value")
        table.add_row("Provider", self.router.active_provider)
        table.add_row("Model", self.router.active_model)
        table.add_row("APIs", str(len(self.router.providers)))
        console.print(table)
      
    def _show_history(self):
        console.print("[dim]Session history saved in ~/.rahul-cli/sessions[/dim]")
      
    # ==================== BUG BOUNTY COMMANDS ====================
    async def _bug_bounty_cmd(self, vuln_type: str, target: str):
        if not target:
            target = Prompt.ask(f"[cyan]Target for {vuln_type}[/cyan]")
        prompt = f"Give complete practical {vuln_type} methodology for: {target}. Include commands and payloads."
        with console.status(f"[cyan]Analyzing {vuln_type}...[/cyan]", spinner="dots"):
            response = await self.router.chat(prompt)
        if response:
            self.display.show_ai_response(response)