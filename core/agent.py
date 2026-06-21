"""
core/agent.py — Autonomous Agent Engine
Executes tasks autonomously with planning
"""

import asyncio
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich import box

console = Console()

class AgentEngine:
    """Autonomous agent that plans and executes tasks"""
      
    def __init__(self, router, memory, rahul_dir: Path):
        self.router = router
        self.memory = memory
        self.rahul_dir = rahul_dir
        self.log: List[Dict] = []
        self.agent_dir = rahul_dir / "agents"
      
    async def execute_task(self, task: str):
        """Execute a task autonomously"""
        console.print(Panel(
            f"[bold cyan]🤖 Agent Task:[/bold cyan] {task}\n\n"
            f"[dim]Planning execution...[/dim]",
            border_style="cyan"
        ))
          
        # First, create a plan
        plan_prompt = f"""
You are an autonomous agent. Create a detailed execution plan for:
TASK: {task}

Respond with:
1. ANALYSIS: What this task requires
2. STEPS: Numbered execution steps (max 8)
3. TOOLS: What tools/commands needed
4. OUTPUT: Expected output format
5. RISKS: Any precautions

Be specific and actionable.
"""
          
        with console.status("[cyan]🧠 Planning...[/cyan]", spinner="dots"):
            plan = await self.router.chat(plan_prompt)
          
        if plan:
            console.print(Panel(
                plan,
                title="[bold]📋 EXECUTION PLAN[/bold]",
                border_style="yellow"
            ))
          
        # Execute
        exec_prompt = f"""
Execute this task and provide complete results:
TASK: {task}

Provide:
1. Complete commands to run
2. Expected outputs
3. Analysis of results
4. Recommendations
5. Next steps

Be thorough and practical.
"""
          
        with console.status(
            "[cyan]⚡ Executing...[/cyan]", spinner="dots"
        ):
            result = await self.router.chat(exec_prompt)
          
        if result:
            console.print(Panel(
                result,
                title="[bold green]✓ TASK RESULT[/bold green]",
                border_style="green"
            ))
          
        # Log the task
        self._log_task(task, plan or "", result or "")
      
    async def parallel_execute(self, tasks: List[str]):
        """Execute multiple tasks in parallel"""
        if not tasks:
            return
          
        console.print(Panel(
            f"[bold cyan]⚡ Parallel Execution:[/bold cyan] {len(tasks)} tasks\n" +
            "\n".join(f"  [{i+1}] {t}" for i, t in enumerate(tasks)),
            border_style="cyan"
        ))
          
        async def run_single_task(i: int, task: str):
            console.print(f"[cyan]→ Starting Task {i+1}: {task[:50]}[/cyan]")
            prompt = f"""Bug bounty task (be concise):
TASK: {task}
Provide: commands, payloads, and key findings."""
            result = await self.router.chat(prompt)
            return i, task, result
          
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            results = await asyncio.gather(
                *[run_single_task(i, t) for i, t in enumerate(tasks)],
                return_exceptions=True
            )
          
        for result in results:
            if isinstance(result, Exception):
                console.print(f"[red]✗ Task failed: {result}[/red]")
                continue
            idx, task, output = result
            if output:
                console.print(Panel(
                    output,
                    title=f"[bold]Task {idx+1}: {task[:40]}[/bold]",
                    border_style="green"
                ))
          
        console.print(f"[green]✓ All {len(tasks)} tasks completed![/green]")
      
    async def create_plan(self, goal: str):
        """Create detailed execution plan without executing"""
        prompt = f"""
Create a comprehensive bug bounty plan for:
GOAL: {goal}

Include:
1. Phase-wise approach (Recon → Scan → Exploit → Report)
2. Specific tools for each phase
3. Exact commands with placeholders
4. Time estimates
5. Priority order
6. Success metrics
7. Documentation approach

Format as a professional bug bounty plan.
"""
        with console.status("[cyan]🧠 Creating plan...[/cyan]", spinner="dots"):
            plan = await self.router.chat(prompt)
          
        if plan:
            console.print(Panel(
                plan,
                title=f"[bold]📋 PLAN: {goal[:50]}[/bold]",
                border_style="yellow"
            ))
            plan_file = self.agent_dir / f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            plan_file.write_text(f"# Plan: {goal}\n\n{plan}")
            console.print(f"[dim]💾 Plan saved: {plan_file.name}[/dim]")
      
    def show_log(self):
        """Show agent activity log"""
        if not self.log:
            console.print("[yellow]No agent activity yet[/yellow]")
            return
          
        table = Table(
            title="🤖 Agent Log",
            box=box.ROUNDED,
            border_style="cyan"
        )
        table.add_column("Time", style="dim", width=20)
        table.add_column("Task", style="white", width=50)
        table.add_column("Status", width=10)
          
        for entry in self.log[-20:]:
            table.add_row(
                entry["time"][:16],
                entry["task"][:50],
                "[green]✓ Done[/green]"
            )
        console.print(table)
      
    def _log_task(self, task: str, plan: str, result: str):
        """Log completed task"""
        entry = {
            "time": datetime.now().isoformat(),
            "task": task,
            "plan_length": len(plan),
            "result_length": len(result)
        }
        self.log.append(entry)
        log_file = self.agent_dir / "tasks"
        log_file.mkdir(exist_ok=True)
        task_file = log_file / f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(task_file, 'w') as f:
            json.dump({
                **entry,
                "full_plan": plan,
                "full_result": result
            }, f, indent=2)