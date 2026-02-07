"""
Coda Agent - Monitoring Dashboard
Real-time status and metrics visualization
"""

import asyncio
import os
from datetime import datetime, timedelta
from typing import Dict, Any
import json

try:
    from rich.console import Console
    from rich.table import Table
    from rich.live import Live
    from rich.panel import Panel
    from rich.layout import Layout
    from rich import box
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    print("Install 'rich' for better dashboard: pip install rich")


class CodaMonitor:
    """Monitor Coda's health and performance"""
    
    def __init__(self):
        self.console = Console() if RICH_AVAILABLE else None
        self.metrics = {
            "uptime": 0,
            "total_mentions": 0,
            "replies_sent": 0,
            "casts_posted": 0,
            "skills_learned": 0,
            "collaborations": 0,
            "tokens_deployed": 0,
            "nfts_minted": 0,
            "eth_balance": 0.0,
            "gas_spent": 0.0,
            "api_calls": 0,
            "errors": 0,
            "last_activity": None,
        }
        self.start_time = datetime.now()
    
    def update_metric(self, metric: str, value: Any):
        """Update a metric"""
        if metric in self.metrics:
            self.metrics[metric] = value
    
    def increment_metric(self, metric: str, amount: int = 1):
        """Increment a counter metric"""
        if metric in self.metrics:
            self.metrics[metric] += amount
    
    def get_uptime(self) -> str:
        """Get formatted uptime"""
        delta = datetime.now() - self.start_time
        days = delta.days
        hours = delta.seconds // 3600
        minutes = (delta.seconds % 3600) // 60
        
        if days > 0:
            return f"{days}d {hours}h {minutes}m"
        elif hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    
    def generate_dashboard(self) -> Layout:
        """Generate Rich dashboard layout"""
        if not RICH_AVAILABLE:
            return None
        
        layout = Layout()
        
        layout.split(
            Layout(name="header", size=3),
            Layout(name="body", ratio=1),
            Layout(name="footer", size=3)
        )
        
        layout["body"].split_row(
            Layout(name="left"),
            Layout(name="right")
        )
        
        # Header
        header_text = "[bold magenta]🌱 CODA AGENT DASHBOARD 🌱[/bold magenta]"
        layout["header"].update(Panel(header_text, box=box.DOUBLE))
        
        # Left panel - Status
        status_table = Table(show_header=False, box=box.SIMPLE)
        status_table.add_column("Metric", style="cyan")
        status_table.add_column("Value", style="green")
        
        status_table.add_row("Status", "🟢 Online" if self.metrics["errors"] < 10 else "🟡 Degraded")
        status_table.add_row("Uptime", self.get_uptime())
        status_table.add_row("Last Activity", str(self.metrics["last_activity"])[:19] if self.metrics["last_activity"] else "N/A")
        status_table.add_row("Total Errors", str(self.metrics["errors"]))
        
        layout["left"].update(Panel(status_table, title="[bold]System Status[/bold]", border_style="blue"))
        
        # Right panel - Metrics
        metrics_table = Table(show_header=False, box=box.SIMPLE)
        metrics_table.add_column("Metric", style="cyan")
        metrics_table.add_column("Value", style="yellow")
        
        metrics_table.add_row("💬 Mentions Received", str(self.metrics["total_mentions"]))
        metrics_table.add_row("↩️ Replies Sent", str(self.metrics["replies_sent"]))
        metrics_table.add_row("📢 Casts Posted", str(self.metrics["casts_posted"]))
        metrics_table.add_row("🎓 Skills Learned", str(self.metrics["skills_learned"]))
        metrics_table.add_row("🤝 Collaborations", str(self.metrics["collaborations"]))
        metrics_table.add_row("🪙 Tokens Deployed", str(self.metrics["tokens_deployed"]))
        metrics_table.add_row("🖼️ NFTs Minted", str(self.metrics["nfts_minted"]))
        
        layout["right"].update(Panel(metrics_table, title="[bold]Activity Metrics[/bold]", border_style="green"))
        
        # Footer - Blockchain
        blockchain_text = (
            f"💰 ETH Balance: {self.metrics['eth_balance']:.4f} ETH | "
            f"⛽ Gas Spent: {self.metrics['gas_spent']:.4f} ETH | "
            f"📡 API Calls: {self.metrics['api_calls']}"
        )
        layout["footer"].update(Panel(blockchain_text, style="bold yellow"))
        
        return layout
    
    def print_dashboard_simple(self):
        """Print dashboard without Rich"""
        print("\n" + "="*60)
        print("  🌱 CODA AGENT DASHBOARD 🌱")
        print("="*60)
        print(f"\nStatus: {'🟢 Online' if self.metrics['errors'] < 10 else '🟡 Degraded'}")
        print(f"Uptime: {self.get_uptime()}")
        print(f"Last Activity: {self.metrics['last_activity']}")
        print(f"\nActivity Metrics:")
        print(f"  💬 Mentions: {self.metrics['total_mentions']}")
        print(f"  ↩️ Replies: {self.metrics['replies_sent']}")
        print(f"  📢 Casts: {self.metrics['casts_posted']}")
        print(f"  🎓 Skills: {self.metrics['skills_learned']}")
        print(f"  🤝 Collaborations: {self.metrics['collaborations']}")
        print(f"\nBlockchain:")
        print(f"  💰 Balance: {self.metrics['eth_balance']:.4f} ETH")
        print(f"  ⛽ Gas: {self.metrics['gas_spent']:.4f} ETH")
        print(f"  🪙 Tokens: {self.metrics['tokens_deployed']}")
        print(f"  🖼️ NFTs: {self.metrics['nfts_minted']}")
        print(f"\nSystem:")
        print(f"  📡 API Calls: {self.metrics['api_calls']}")
        print(f"  ❌ Errors: {self.metrics['errors']}")
        print("="*60 + "\n")
    
    async def run_dashboard(self):
        """Run live updating dashboard"""
        if RICH_AVAILABLE:
            with Live(self.generate_dashboard(), refresh_per_second=1, screen=True) as live:
                while True:
                    await asyncio.sleep(1)
                    live.update(self.generate_dashboard())
        else:
            while True:
                self.print_dashboard_simple()
                await asyncio.sleep(5)
    
    def save_metrics(self, filepath: str = "metrics.json"):
        """Save metrics to file"""
        data = {
            "timestamp": datetime.now().isoformat(),
            "uptime_seconds": (datetime.now() - self.start_time).total_seconds(),
            "metrics": self.metrics
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def load_metrics(self, filepath: str = "metrics.json"):
        """Load metrics from file"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
                self.metrics = data.get("metrics", self.metrics)
                return True
        except FileNotFoundError:
            return False
    
    def generate_report(self) -> str:
        """Generate text report"""
        report = f"""
╔═══════════════════════════════════════════════════════════╗
║                  CODA PERFORMANCE REPORT                  ║
╚═══════════════════════════════════════════════════════════╝

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Uptime: {self.get_uptime()}

SOCIAL ENGAGEMENT
─────────────────
• Mentions Received:    {self.metrics['total_mentions']:,}
• Replies Sent:         {self.metrics['replies_sent']:,}
• Casts Posted:         {self.metrics['casts_posted']:,}
• Engagement Rate:      {(self.metrics['replies_sent'] / max(1, self.metrics['total_mentions']) * 100):.1f}%

LEARNING & GROWTH
─────────────────
• Skills Learned:       {self.metrics['skills_learned']}
• Active Collaborations: {self.metrics['collaborations']}

BLOCKCHAIN ACTIVITY
───────────────────
• Tokens Deployed:      {self.metrics['tokens_deployed']}
• NFTs Minted:         {self.metrics['nfts_minted']}
• ETH Balance:         {self.metrics['eth_balance']:.4f} ETH
• Gas Spent:           {self.metrics['gas_spent']:.4f} ETH

SYSTEM HEALTH
─────────────
• API Calls:           {self.metrics['api_calls']:,}
• Errors:              {self.metrics['errors']}
• Error Rate:          {(self.metrics['errors'] / max(1, self.metrics['api_calls']) * 100):.2f}%
• Last Activity:       {self.metrics['last_activity']}

╔═══════════════════════════════════════════════════════════╗
║                    STATUS: {'🟢 HEALTHY' if self.metrics['errors'] < 10 else '🟡 DEGRADED'}                  ║
╚═══════════════════════════════════════════════════════════╝
"""
        return report


# Standalone monitoring script
async def main():
    """Run monitoring dashboard"""
    print("Starting Coda Monitor...")
    
    monitor = CodaMonitor()
    
    # Load existing metrics if available
    monitor.load_metrics()
    
    # Simulate some metrics for demo
    monitor.update_metric("total_mentions", 42)
    monitor.update_metric("replies_sent", 38)
    monitor.update_metric("casts_posted", 15)
    monitor.update_metric("skills_learned", 7)
    monitor.update_metric("eth_balance", 0.0523)
    monitor.update_metric("gas_spent", 0.0012)
    monitor.update_metric("api_calls", 234)
    monitor.update_metric("last_activity", datetime.now())
    
    try:
        # Run dashboard
        await monitor.run_dashboard()
    except KeyboardInterrupt:
        print("\n\nGenerating final report...")
        print(monitor.generate_report())
        monitor.save_metrics()
        print("\nMetrics saved to metrics.json")


if __name__ == "__main__":
    asyncio.run(main())
