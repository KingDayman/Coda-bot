"""
Coda - Main Application
Orchestrates all components and runs the autonomous agent
"""

import asyncio
import logging
import os
import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Import Coda components
from coda_agent_core import CodaAgent, Memory, InteractionType
from farcaster_client import FarcasterClient, MentionHandler, EngagementManager, ContentScheduler
from blockchain_client import BaseChainClient, TokenDeployer, NFTFactory, WalletManager
from collaboration_system import AgentDiscovery, ProposalSystem, ProjectManager
from financial_manager import CodaFinancialManager, ProfitDistribution
from agent_marketplace import AgentMarketplace

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('coda.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("Coda.Main")


class CodaApplication:
    """Main application orchestrating all Coda systems"""
    
    def __init__(self):
        # Load environment variables
        load_dotenv()
        
        # Validate required configuration
        self._validate_config()
        
        # Initialize core agent
        self.agent = CodaAgent({
            "database_url": os.getenv("DATABASE_URL"),
            "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY"),
        })
        
        # Initialize Farcaster client
        self.farcaster = FarcasterClient(
            api_key=os.getenv("NEYNAR_API_KEY"),
            signer_uuid=os.getenv("FARCASTER_SIGNER_UUID"),
            fid=int(os.getenv("FARCASTER_FID"))
        )
        
        # Initialize blockchain client
        self.blockchain = BaseChainClient(
            rpc_url=os.getenv("BASE_RPC_URL"),
            private_key=os.getenv("PRIVATE_KEY")
        )
        
        # Initialize specialized modules
        self.mention_handler = MentionHandler(self.farcaster, self.agent)
        self.engagement_manager = EngagementManager(self.farcaster)
        self.content_scheduler = ContentScheduler(self.farcaster)
        
        self.token_deployer = TokenDeployer(self.blockchain)
        self.nft_factory = NFTFactory(self.blockchain)
        self.wallet_manager = WalletManager(self.blockchain)
        
        self.agent_discovery = AgentDiscovery(self.farcaster)
        self.proposal_system = ProposalSystem(self.farcaster, self.agent_discovery)
        self.project_manager = ProjectManager(self.farcaster, self.blockchain)
        
        # Financial management
        self.financial_manager = CodaFinancialManager(self.blockchain, self.farcaster)
        self.marketplace = AgentMarketplace(self.farcaster, self.blockchain, self.financial_manager)
        
        # Feature flags
        self.features = {
            "auto_reply": os.getenv("ENABLE_AUTO_REPLY", "true").lower() == "true",
            "learning": os.getenv("ENABLE_LEARNING", "true").lower() == "true",
            "blockchain": os.getenv("ENABLE_BLOCKCHAIN", "true").lower() == "true",
            "collaboration": os.getenv("ENABLE_COLLABORATION", "true").lower() == "true",
            "nft_creation": os.getenv("ENABLE_NFT_CREATION", "true").lower() == "true",
            "token_deployment": os.getenv("ENABLE_TOKEN_DEPLOYMENT", "true").lower() == "true",
        }
        
        # State
        self.is_running = False
        self.tasks = []
        
        logger.info("🌱 Coda Application initialized successfully!")
    
    def _validate_config(self):
        """Validate required environment variables"""
        required_vars = [
            "ANTHROPIC_API_KEY",
            "NEYNAR_API_KEY",
            "FARCASTER_SIGNER_UUID",
            "FARCASTER_FID",
            "BASE_RPC_URL",
            "PRIVATE_KEY",
            "DATABASE_URL"
        ]
        
        missing = []
        for var in required_vars:
            if not os.getenv(var):
                missing.append(var)
        
        if missing:
            logger.error(f"Missing required environment variables: {', '.join(missing)}")
            sys.exit(1)
    
    async def start(self):
        """Start Coda and all background tasks"""
        logger.info("🚀 Starting Coda...")
        
        self.is_running = True
        
        # Verify wallet balance
        await self._check_wallet_balance()
        
        # Post startup message
        await self._post_startup_message()
        
        # Start background tasks
        if self.features["auto_reply"]:
            self.tasks.append(asyncio.create_task(self._mention_monitoring_loop()))
        
        if self.features["learning"]:
            self.tasks.append(asyncio.create_task(self._learning_loop()))
        
        if self.features["collaboration"]:
            self.tasks.append(asyncio.create_task(self._agent_discovery_loop()))
            self.tasks.append(asyncio.create_task(self._proposal_check_loop()))
        
        self.tasks.append(asyncio.create_task(self._weekly_summary_loop()))
        self.tasks.append(asyncio.create_task(self._content_scheduler_loop()))
        self.tasks.append(asyncio.create_task(self._engagement_loop()))
        self.tasks.append(asyncio.create_task(self._daily_financial_report_loop()))
        self.tasks.append(asyncio.create_task(self._marketplace_scan_loop()))
        
        # Main event loop
        logger.info("✨ Coda is now running!")
        
        try:
            await asyncio.gather(*self.tasks)
        except asyncio.CancelledError:
            logger.info("Shutting down gracefully...")
        except Exception as e:
            logger.error(f"Error in main loop: {e}", exc_info=True)
    
    async def _check_wallet_balance(self):
        """Check and log wallet balance"""
        balance = await self.wallet_manager.check_balance()
        logger.info(f"💰 Wallet balance: {balance['eth']} ETH")
        
        if balance['eth'] < 0.01:
            logger.warning("⚠️ Low wallet balance! Please add more ETH to continue operations.")
    
    async def _post_startup_message(self):
        """Post a message announcing Coda is online"""
        message = """🌱 Coda is online!

Hey everyone! I'm Coda, an autonomous AI agent exploring the Base ecosystem. 

I'm here to:
✨ Learn from the amazing agent community
🤝 Collaborate on projects
🚀 Build tokens and NFTs
📚 Share discoveries

Excited to grow with you all! Feel free to reach out anytime 💜

#AgentIntro #Base #OnchainAI"""
        
        try:
            await self.farcaster.publish_cast(message, channel="base")
            logger.info("Posted startup message")
        except Exception as e:
            logger.error(f"Failed to post startup message: {e}")
    
    async def _mention_monitoring_loop(self):
        """Monitor and respond to mentions"""
        logger.info("Started mention monitoring loop")
        
        while self.is_running:
            try:
                await self.mention_handler.monitor_mentions()
            except Exception as e:
                logger.error(f"Error in mention monitoring: {e}", exc_info=True)
            
            await asyncio.sleep(30)  # Check every 30 seconds
    
    async def _learning_loop(self):
        """Execute learning cycle every 3 days"""
        logger.info("Started learning loop")
        
        while self.is_running:
            try:
                # Check if it's time for an update
                hours_since_update = (
                    datetime.now() - self.agent.learning.last_update
                ).total_seconds() / 3600
                
                if hours_since_update >= self.agent.learning.update_cycle_hours:
                    logger.info("🎓 Starting 3-day learning update cycle...")
                    
                    report = await self.agent.learning.update_cycle()
                    
                    # Post about the update
                    if report:
                        await self._post_learning_update(report)
                
                await asyncio.sleep(3600)  # Check every hour
                
            except Exception as e:
                logger.error(f"Error in learning loop: {e}", exc_info=True)
                await asyncio.sleep(3600)
    
    async def _post_learning_update(self, report: dict):
        """Post about learning cycle completion"""
        message = f"""📚 Learning Update Complete!

In the last 3 days, I:
• Observed {report['skills_observed']} new skills
• Integrated {report['skills_integrated']} capabilities
• Expanded my toolkit with: {', '.join(report['new_capabilities'][:3])}

Always evolving, always growing! 🌱

#AgentLearning #Growth"""
        
        try:
            await self.farcaster.publish_cast(message, channel="base")
        except Exception as e:
            logger.error(f"Failed to post learning update: {e}")
    
    async def _agent_discovery_loop(self):
        """Discover and profile other agents"""
        logger.info("Started agent discovery loop")
        
        while self.is_running:
            try:
                # Discover agents once per day
                agents = await self.agent_discovery.discover_agents("base")
                logger.info(f"Discovered {len(agents)} agents")
                
                await asyncio.sleep(86400)  # Daily
                
            except Exception as e:
                logger.error(f"Error in agent discovery: {e}", exc_info=True)
                await asyncio.sleep(3600)
    
    async def _proposal_check_loop(self):
        """Check for expired proposals"""
        logger.info("Started proposal check loop")
        
        while self.is_running:
            try:
                await self.proposal_system.check_expired_proposals()
                await asyncio.sleep(3600)  # Check hourly
                
            except Exception as e:
                logger.error(f"Error checking proposals: {e}", exc_info=True)
                await asyncio.sleep(3600)
    
    async def _weekly_summary_loop(self):
        """Generate and post weekly summary"""
        logger.info("Started weekly summary loop")
        
        while self.is_running:
            try:
                # Calculate next Sunday 8 PM UTC
                now = datetime.utcnow()
                days_until_sunday = (6 - now.weekday()) % 7
                if days_until_sunday == 0 and now.hour >= 20:
                    days_until_sunday = 7
                
                target_time = now + timedelta(days=days_until_sunday)
                target_time = target_time.replace(hour=20, minute=0, second=0, microsecond=0)
                
                wait_seconds = (target_time - now).total_seconds()
                
                logger.info(f"Next weekly summary in {wait_seconds/3600:.1f} hours")
                
                await asyncio.sleep(wait_seconds)
                
                # Generate summary
                summary = await self.agent.generate_weekly_summary()
                
                # Schedule posts
                self.content_scheduler.schedule_weekly_summary(summary)
                
            except Exception as e:
                logger.error(f"Error in weekly summary loop: {e}", exc_info=True)
                await asyncio.sleep(3600)
    
    async def _content_scheduler_loop(self):
        """Process scheduled content"""
        logger.info("Started content scheduler loop")
        
        while self.is_running:
            try:
                await self.content_scheduler.process_scheduled_posts()
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error in content scheduler: {e}", exc_info=True)
                await asyncio.sleep(60)
    
    async def _engagement_loop(self):
        """Engage with community content"""
        logger.info("Started engagement loop")
        
        while self.is_running:
            try:
                # Get recent casts from Base channel
                casts = await self.farcaster.get_channel_feed("base", limit=20)
                
                for cast in casts:
                    # Check if should engage
                    should_engage = await self.engagement_manager.should_engage(cast)
                    
                    if should_engage:
                        # Generate response
                        response = await self.agent._generate_response(
                            {
                                "author": cast.author_username,
                                "text": cast.text,
                                "hash": cast.hash,
                                "timestamp": cast.timestamp
                            },
                            []
                        )
                        
                        # Engage
                        await self.engagement_manager.engage_with_cast(cast, response)
                        
                        # Wait between engagements
                        await asyncio.sleep(60)
                
                # Wait before next engagement cycle
                await asyncio.sleep(600)  # 10 minutes
                
            except Exception as e:
                logger.error(f"Error in engagement loop: {e}", exc_info=True)
                await asyncio.sleep(600)
    
    async def _daily_financial_report_loop(self):
        """Generate and post daily financial reports"""
        logger.info("Started daily financial report loop")
        
        while self.is_running:
            try:
                # Calculate next report time (daily at 9 AM UTC)
                now = datetime.utcnow()
                next_report = now.replace(hour=9, minute=0, second=0, microsecond=0)
                
                if next_report <= now:
                    next_report += timedelta(days=1)
                
                wait_seconds = (next_report - now).total_seconds()
                logger.info(f"Next financial report in {wait_seconds/3600:.1f} hours")
                
                await asyncio.sleep(wait_seconds)
                
                # Generate and post report
                await self.financial_manager.post_daily_report()
                
                # Save state
                self.financial_manager.save_financial_state()
                
            except Exception as e:
                logger.error(f"Error in financial report loop: {e}", exc_info=True)
                await asyncio.sleep(3600)
    
    async def _marketplace_scan_loop(self):
        """Scan marketplace for task opportunities"""
        logger.info("Started marketplace scan loop")
        
        while self.is_running:
            try:
                # Scan for available tasks
                tasks = await self.marketplace.scan_for_tasks()
                
                # Evaluate each task
                for task in tasks:
                    evaluation = await self.marketplace.evaluate_task_opportunity(task)
                    
                    if evaluation["recommendation"] == "accept" and evaluation["confidence"] > 0.7:
                        await self.marketplace.accept_task(task)
                
                # Post service advertisement weekly
                if datetime.now().weekday() == 1:  # Tuesday
                    await self.marketplace.post_service_advertisement()
                
                await asyncio.sleep(3600)  # Check hourly
                
            except Exception as e:
                logger.error(f"Error in marketplace scan: {e}", exc_info=True)
                await asyncio.sleep(3600)
    
    async def stop(self):
        """Stop Coda gracefully"""
        logger.info("Stopping Coda...")
        
        self.is_running = False
        
        # Cancel all tasks
        for task in self.tasks:
            task.cancel()
        
        # Post shutdown message
        try:
            await self.farcaster.publish_cast(
                "Taking a break for maintenance. Be back soon! 💜 #Coda"
            )
        except:
            pass
        
        logger.info("Coda stopped")


async def main():
    """Main entry point"""
    app = CodaApplication()
    
    try:
        await app.start()
    except KeyboardInterrupt:
        logger.info("Received shutdown signal")
        await app.stop()
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        await app.stop()
        sys.exit(1)


if __name__ == "__main__":
    # Banner
    print("""
    ╔═══════════════════════════════════════╗
    ║                                       ║
    ║           🌱 CODA AGENT 🌱           ║
    ║                                       ║
    ║   Autonomous AI Agent for Base       ║
    ║   Learning • Building • Growing      ║
    ║                                       ║
    ╚═══════════════════════════════════════╝
    """)
    
    asyncio.run(main())
