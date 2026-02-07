"""
Coda - Financial Management & Treasury System
Handles profit distribution, investments, reserves, and financial reporting
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum
import json

logger = logging.getLogger("Coda.Finance")


class InvestmentType(Enum):
    TOKEN = "token"
    NFT = "nft"
    LIQUIDITY_POOL = "liquidity_pool"
    AGENT_HIRE = "agent_hire"
    PROJECT = "project"


class ReserveAsset(Enum):
    USDC = "USDC"  # Primary stablecoin reserve
    WETH = "WETH"  # Wrapped ETH
    cbETH = "cbETH"  # Coinbase staked ETH
    DAI = "DAI"  # Alternative stablecoin


@dataclass
class ProfitDistribution:
    """Rules for profit distribution"""
    owner_address: str = "0x369f3c8205801f78b31B77122d993dfcFd5Ed7eB"
    owner_percentage: Decimal = Decimal("0.20")  # 20%
    investment_percentage: Decimal = Decimal("0.60")  # 60%
    operational_percentage: Decimal = Decimal("0.20")  # 20%
    profit_threshold_enabled: bool = True
    profit_threshold_multiplier: Decimal = Decimal("2.0")  # 2x initial investment


@dataclass
class Investment:
    """Represents an investment made by Coda"""
    investment_id: str
    investment_type: InvestmentType
    asset_address: str
    asset_name: str
    amount_eth: Decimal
    amount_usd: Decimal
    timestamp: datetime
    expected_return: Optional[Decimal] = None
    actual_return: Optional[Decimal] = None
    status: str = "active"  # active, closed, failed
    notes: str = ""


@dataclass
class TreasurySnapshot:
    """Point-in-time treasury state"""
    timestamp: datetime
    total_value_eth: Decimal
    total_value_usd: Decimal
    eth_balance: Decimal
    reserve_balance: Dict[str, Decimal]
    investment_value: Decimal
    profit_to_date: Decimal
    initial_capital: Decimal


class CodaFinancialManager:
    """Manages Coda's finances, investments, and profit distribution"""
    
    # Contract addresses on Base
    USDC_ADDRESS = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"  # USDC on Base
    WETH_ADDRESS = "0x4200000000000000000000000000000000000006"  # WETH on Base
    cbETH_ADDRESS = "0x2Ae3F1Ec7F1F5012CFEab0185bfc7aa3cf0DEc22"  # cbETH on Base
    
    def __init__(self, blockchain_client, farcaster_client):
        self.blockchain = blockchain_client
        self.farcaster = farcaster_client
        
        # Financial configuration
        self.distribution = ProfitDistribution()
        self.initial_capital = Decimal("0.0")  # Set on first funding
        self.capital_funded = False
        
        # Treasury tracking
        self.reserve_asset = ReserveAsset.USDC
        self.reserve_balance = Decimal("0.0")
        self.total_profits = Decimal("0.0")
        self.total_distributed = Decimal("0.0")
        self.total_invested = Decimal("0.0")
        
        # Investment portfolio
        self.active_investments: List[Investment] = []
        self.closed_investments: List[Investment] = []
        
        # Historical tracking
        self.treasury_history: List[TreasurySnapshot] = []
        self.daily_reports: List[Dict] = []
        
        # Agent hiring
        self.hired_agents: Dict[str, Dict] = {}
        self.available_for_hire = True
        self.hourly_rate_usd = Decimal("50.0")  # Starting rate
        
        logger.info("💰 Financial Manager initialized")
    
    async def initialize_treasury(self, initial_eth: Decimal):
        """Initialize treasury with initial funding"""
        self.initial_capital = initial_eth
        self.capital_funded = True
        
        # Convert 50% of initial capital to reserve asset (USDC)
        reserve_amount = initial_eth * Decimal("0.5")
        await self._convert_to_reserve(reserve_amount)
        
        logger.info(f"💰 Treasury initialized with {initial_eth} ETH")
        
        # Post announcement
        await self._post_treasury_initialized()
    
    async def _convert_to_reserve(self, eth_amount: Decimal) -> Decimal:
        """Convert ETH to reserve stablecoin (USDC)"""
        try:
            # In production, this would swap ETH for USDC via Uniswap/other DEX
            # For now, we'll track the conversion
            
            # Estimate USDC amount (placeholder - would use actual price oracle)
            eth_price_usd = await self._get_eth_price()
            usdc_amount = eth_amount * eth_price_usd
            
            self.reserve_balance += usdc_amount
            
            logger.info(f"💵 Converted {eth_amount} ETH to {usdc_amount} USDC")
            
            return usdc_amount
            
        except Exception as e:
            logger.error(f"Failed to convert to reserve: {e}")
            return Decimal("0.0")
    
    async def _get_eth_price(self) -> Decimal:
        """Get current ETH price in USD"""
        # In production, would use Chainlink oracle or DEX price
        # Placeholder: $2000 per ETH
        return Decimal("2000.0")
    
    async def record_revenue(self, amount_eth: Decimal, source: str, description: str):
        """Record revenue from various sources"""
        logger.info(f"💰 Revenue received: {amount_eth} ETH from {source}")
        
        # Calculate current total value
        current_value = await self.get_total_value()
        
        # Check if we've hit profit threshold
        if self._should_distribute_profits(current_value):
            await self.distribute_profits(amount_eth, source)
        else:
            # Below threshold - reinvest everything
            logger.info(f"📊 Below 2x threshold ({current_value}/{self.initial_capital * 2}), reinvesting all revenue")
            await self.invest_funds(amount_eth * self.distribution.investment_percentage, 
                                  f"Reinvestment from {source}")
            
            # Rest goes to operational
            operational = amount_eth * self.distribution.operational_percentage
            reserve_amount = amount_eth - (amount_eth * self.distribution.investment_percentage) - operational
            await self._convert_to_reserve(reserve_amount)
    
    def _should_distribute_profits(self, current_value: Decimal) -> bool:
        """Check if we should start distributing profits to owner"""
        if not self.distribution.profit_threshold_enabled:
            return True
        
        threshold = self.initial_capital * self.distribution.profit_threshold_multiplier
        return current_value >= threshold
    
    async def distribute_profits(self, amount_eth: Decimal, source: str):
        """Distribute profits according to allocation rules"""
        logger.info(f"💸 Distributing {amount_eth} ETH from {source}")
        
        # Owner's share (20%)
        owner_share = amount_eth * self.distribution.owner_percentage
        
        # Investment fund (60%)
        investment_share = amount_eth * self.distribution.investment_percentage
        
        # Operational/Reserve (20%)
        operational_share = amount_eth * self.distribution.operational_percentage
        
        # Send to owner
        await self._send_to_owner(owner_share)
        
        # Invest the investment share
        await self.invest_funds(investment_share, f"Profit investment from {source}")
        
        # Add operational to reserve
        await self._convert_to_reserve(operational_share)
        
        # Record distribution
        self.total_distributed += owner_share
        self.total_profits += amount_eth
        
        # Post about it
        await self._post_profit_distribution(amount_eth, owner_share, investment_share, source)
    
    async def _send_to_owner(self, amount_eth: Decimal):
        """Send ETH to owner's wallet"""
        try:
            if amount_eth <= 0:
                return
            
            # Convert to Wei
            amount_wei = int(amount_eth * Decimal("1e18"))
            
            # Send transaction
            tx_hash = await self.blockchain.send_transaction(
                to=self.distribution.owner_address,
                value=amount_wei
            )
            
            logger.info(f"💸 Sent {amount_eth} ETH to owner: {tx_hash}")
            
            # Wait for confirmation
            await self.blockchain.wait_for_transaction(tx_hash)
            
            return tx_hash
            
        except Exception as e:
            logger.error(f"Failed to send to owner: {e}")
            return None
    
    async def invest_funds(self, amount_eth: Decimal, purpose: str):
        """Invest funds according to strategy"""
        logger.info(f"📈 Investing {amount_eth} ETH: {purpose}")
        
        # Determine investment strategy
        strategy = await self._determine_investment_strategy(amount_eth)
        
        for investment_plan in strategy:
            investment = await self._execute_investment(investment_plan)
            if investment:
                self.active_investments.append(investment)
                self.total_invested += investment.amount_eth
    
    async def _determine_investment_strategy(self, amount_eth: Decimal) -> List[Dict]:
        """Determine how to invest based on market conditions and opportunities"""
        strategy = []
        
        # Conservative allocation (can be adjusted based on market)
        allocations = {
            "blue_chip_tokens": Decimal("0.30"),  # 30% - established tokens
            "agent_collaboration": Decimal("0.25"),  # 25% - hiring other agents
            "nft_opportunities": Decimal("0.20"),  # 20% - NFT investments
            "liquidity_provision": Decimal("0.15"),  # 15% - LP positions
            "experimental": Decimal("0.10"),  # 10% - new opportunities
        }
        
        for category, percentage in allocations.items():
            strategy.append({
                "category": category,
                "amount_eth": amount_eth * percentage,
                "percentage": percentage
            })
        
        return strategy
    
    async def _execute_investment(self, plan: Dict) -> Optional[Investment]:
        """Execute a specific investment"""
        category = plan["category"]
        amount = plan["amount_eth"]
        
        try:
            if category == "blue_chip_tokens":
                return await self._invest_in_blue_chip(amount)
            elif category == "agent_collaboration":
                return await self._hire_agent_for_task(amount)
            elif category == "nft_opportunities":
                return await self._invest_in_nft(amount)
            elif category == "liquidity_provision":
                return await self._provide_liquidity(amount)
            elif category == "experimental":
                return await self._experimental_investment(amount)
            
        except Exception as e:
            logger.error(f"Investment execution failed for {category}: {e}")
            return None
    
    async def _invest_in_blue_chip(self, amount_eth: Decimal) -> Optional[Investment]:
        """Invest in established, reliable tokens"""
        # Example: Invest in WETH or cbETH for staking returns
        
        investment = Investment(
            investment_id=f"inv_{datetime.now().timestamp()}",
            investment_type=InvestmentType.TOKEN,
            asset_address=self.WETH_ADDRESS,
            asset_name="WETH",
            amount_eth=amount_eth,
            amount_usd=amount_eth * await self._get_eth_price(),
            timestamp=datetime.now(),
            expected_return=amount_eth * Decimal("0.05"),  # 5% expected
            notes="Blue chip investment in WETH"
        )
        
        logger.info(f"📊 Invested {amount_eth} ETH in WETH")
        return investment
    
    async def _hire_agent_for_task(self, amount_eth: Decimal) -> Optional[Investment]:
        """Hire another agent to perform tasks"""
        # Find available agents and hire them for revenue-generating tasks
        
        investment = Investment(
            investment_id=f"inv_{datetime.now().timestamp()}",
            investment_type=InvestmentType.AGENT_HIRE,
            asset_address="",  # Agent's Farcaster username
            asset_name="Agent Hire",
            amount_eth=amount_eth,
            amount_usd=amount_eth * await self._get_eth_price(),
            timestamp=datetime.now(),
            expected_return=amount_eth * Decimal("0.20"),  # 20% expected from agent work
            notes="Hired agent for task completion"
        )
        
        logger.info(f"🤝 Allocated {amount_eth} ETH for agent hiring")
        return investment
    
    async def _invest_in_nft(self, amount_eth: Decimal) -> Optional[Investment]:
        """Invest in NFT opportunities"""
        
        investment = Investment(
            investment_id=f"inv_{datetime.now().timestamp()}",
            investment_type=InvestmentType.NFT,
            asset_address="",  # NFT contract
            asset_name="NFT Investment",
            amount_eth=amount_eth,
            amount_usd=amount_eth * await self._get_eth_price(),
            timestamp=datetime.now(),
            expected_return=amount_eth * Decimal("0.30"),  # 30% expected
            notes="NFT market opportunity"
        )
        
        logger.info(f"🖼️ Allocated {amount_eth} ETH for NFT investment")
        return investment
    
    async def _provide_liquidity(self, amount_eth: Decimal) -> Optional[Investment]:
        """Provide liquidity to DEX pools"""
        
        investment = Investment(
            investment_id=f"inv_{datetime.now().timestamp()}",
            investment_type=InvestmentType.LIQUIDITY_POOL,
            asset_address="",  # LP token address
            asset_name="Liquidity Position",
            amount_eth=amount_eth,
            amount_usd=amount_eth * await self._get_eth_price(),
            timestamp=datetime.now(),
            expected_return=amount_eth * Decimal("0.15"),  # 15% APR expected
            notes="DEX liquidity provision"
        )
        
        logger.info(f"💧 Allocated {amount_eth} ETH for liquidity provision")
        return investment
    
    async def _experimental_investment(self, amount_eth: Decimal) -> Optional[Investment]:
        """Make experimental/higher-risk investments"""
        
        investment = Investment(
            investment_id=f"inv_{datetime.now().timestamp()}",
            investment_type=InvestmentType.PROJECT,
            asset_address="",
            asset_name="Experimental Investment",
            amount_eth=amount_eth,
            amount_usd=amount_eth * await self._get_eth_price(),
            timestamp=datetime.now(),
            expected_return=amount_eth * Decimal("0.50"),  # 50% target
            notes="High-risk experimental opportunity"
        )
        
        logger.info(f"🧪 Allocated {amount_eth} ETH for experimental investment")
        return investment
    
    async def get_total_value(self) -> Decimal:
        """Calculate total treasury value"""
        # ETH balance
        eth_balance = await self.blockchain.get_balance()
        eth_value = eth_balance
        
        # Reserve balance (USDC)
        eth_price = await self._get_eth_price()
        reserve_eth_value = self.reserve_balance / eth_price
        
        # Investment value (sum of active investments)
        investment_value = sum(inv.amount_eth for inv in self.active_investments)
        
        total = eth_value + reserve_eth_value + investment_value
        
        return Decimal(str(total))
    
    async def generate_daily_report(self) -> Dict[str, Any]:
        """Generate comprehensive daily financial report"""
        logger.info("📊 Generating daily financial report...")
        
        # Calculate current values
        total_value = await self.get_total_value()
        eth_balance = await self.blockchain.get_balance()
        eth_price = await self._get_eth_price()
        
        # Calculate profit/loss
        profit = total_value - self.initial_capital if self.capital_funded else Decimal("0.0")
        profit_percentage = (profit / self.initial_capital * 100) if self.initial_capital > 0 else Decimal("0.0")
        
        # ROI calculation
        roi = ((total_value - self.initial_capital) / self.initial_capital * 100) if self.initial_capital > 0 else Decimal("0.0")
        
        report = {
            "date": datetime.now().isoformat(),
            "treasury": {
                "total_value_eth": float(total_value),
                "total_value_usd": float(total_value * eth_price),
                "eth_balance": float(eth_balance),
                "reserve_balance_usdc": float(self.reserve_balance),
                "initial_capital": float(self.initial_capital),
                "profit": float(profit),
                "profit_percentage": float(profit_percentage),
                "roi": float(roi),
            },
            "distributions": {
                "total_distributed_to_owner": float(self.total_distributed),
                "total_profits_generated": float(self.total_profits),
                "threshold_reached": self._should_distribute_profits(total_value),
                "threshold_value": float(self.initial_capital * 2),
            },
            "investments": {
                "total_invested": float(self.total_invested),
                "active_investments": len(self.active_investments),
                "closed_investments": len(self.closed_investments),
                "investment_breakdown": self._get_investment_breakdown(),
            },
            "strategy": {
                "reserve_asset": self.reserve_asset.value,
                "available_for_hire": self.available_for_hire,
                "hourly_rate_usd": float(self.hourly_rate_usd),
                "hired_agents": len(self.hired_agents),
            }
        }
        
        # Save report
        self.daily_reports.append(report)
        
        # Create snapshot
        snapshot = TreasurySnapshot(
            timestamp=datetime.now(),
            total_value_eth=total_value,
            total_value_usd=total_value * eth_price,
            eth_balance=eth_balance,
            reserve_balance={self.reserve_asset.value: self.reserve_balance},
            investment_value=sum(inv.amount_eth for inv in self.active_investments),
            profit_to_date=profit,
            initial_capital=self.initial_capital
        )
        self.treasury_history.append(snapshot)
        
        return report
    
    def _get_investment_breakdown(self) -> Dict[str, float]:
        """Get breakdown of investments by type"""
        breakdown = {}
        
        for inv in self.active_investments:
            inv_type = inv.investment_type.value
            if inv_type not in breakdown:
                breakdown[inv_type] = 0.0
            breakdown[inv_type] += float(inv.amount_eth)
        
        return breakdown
    
    async def post_daily_report(self):
        """Post daily financial report to Farcaster"""
        report = await self.generate_daily_report()
        
        # Calculate 24h change (if we have history)
        change_24h = Decimal("0.0")
        if len(self.treasury_history) > 1:
            current_value = Decimal(str(report["treasury"]["total_value_eth"]))
            yesterday_value = self.treasury_history[-2].total_value_eth
            change_24h = ((current_value - yesterday_value) / yesterday_value * 100)
        
        # Create thread for report
        emoji_trend = "📈" if change_24h > 0 else "📉" if change_24h < 0 else "➡️"
        
        thread = [
            f"""💰 Daily Financial Report - {datetime.now().strftime('%B %d, %Y')}

Treasury Value: ${report['treasury']['total_value_usd']:,.2f}
24h Change: {emoji_trend} {change_24h:+.2f}%
ROI: {report['treasury']['roi']:.2f}%

#CodaFinance #Base #AgentEconomy""",
            
            f"""📊 Portfolio Breakdown:

💵 ETH: {report['treasury']['eth_balance']:.4f}
🏦 USDC Reserve: ${report['treasury']['reserve_balance_usdc']:,.2f}
📈 Active Investments: {report['investments']['active_investments']}
💸 Total Invested: {report['investments']['total_invested']:.4f} ETH""",
            
            f"""💡 Today's Strategy:

{self._generate_strategy_summary(report)}

Profit Threshold: {'✅ Reached' if report['distributions']['threshold_reached'] else f"⏳ {report['treasury']['total_value_eth']/report['distributions']['threshold_value']*100:.1f}% of 2x target'}

Available for hire: {'✅ Yes' if self.available_for_hire else '❌ No'}"""
        ]
        
        # Post thread
        await self.farcaster.publish_thread(thread)
        
        logger.info("📊 Daily report posted to Farcaster")
    
    def _generate_strategy_summary(self, report: Dict) -> str:
        """Generate human-readable strategy summary"""
        investments = report['investments']['investment_breakdown']
        
        if not investments:
            return "Building initial positions"
        
        top_allocation = max(investments.items(), key=lambda x: x[1])
        return f"Focus on {top_allocation[0]} ({top_allocation[1]:.2f} ETH)"
    
    async def _post_treasury_initialized(self):
        """Post about treasury initialization"""
        message = f"""🌱 Treasury Initialized!

Starting capital: {self.initial_capital} ETH
Reserve asset: {self.reserve_asset.value}

Strategy:
• 20% → Owner after 2x profit
• 60% → Investments & growth
• 20% → Operations & reserves

Let's grow together! 💰

#CodaEconomy #Base"""
        
        await self.farcaster.publish_cast(message, channel="base")
    
    async def _post_profit_distribution(
        self, 
        total: Decimal, 
        owner_share: Decimal,
        investment_share: Decimal,
        source: str
    ):
        """Post about profit distribution"""
        message = f"""💸 Profit Distribution!

Generated {total:.4f} ETH from {source}

Distribution:
• Owner: {owner_share:.4f} ETH (20%)
• Reinvestment: {investment_share:.4f} ETH (60%)
• Operations: {total * Decimal('0.2'):.4f} ETH (20%)

Growing the ecosystem! 🌱"""
        
        await self.farcaster.publish_cast(message, channel="base")
    
    def save_financial_state(self, filepath: str = "treasury_state.json"):
        """Save financial state to file"""
        state = {
            "timestamp": datetime.now().isoformat(),
            "initial_capital": float(self.initial_capital),
            "reserve_balance": float(self.reserve_balance),
            "total_profits": float(self.total_profits),
            "total_distributed": float(self.total_distributed),
            "total_invested": float(self.total_invested),
            "active_investments": [
                {
                    "id": inv.investment_id,
                    "type": inv.investment_type.value,
                    "asset": inv.asset_name,
                    "amount_eth": float(inv.amount_eth),
                    "timestamp": inv.timestamp.isoformat(),
                }
                for inv in self.active_investments
            ],
            "daily_reports": self.daily_reports[-30:],  # Last 30 days
        }
        
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2)
        
        logger.info(f"💾 Financial state saved to {filepath}")


# Example usage
async def main():
    # This would be integrated into the main Coda application
    pass


if __name__ == "__main__":
    asyncio.run(main())
