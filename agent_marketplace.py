"""
Coda - Agent Hiring Marketplace
Allows Coda to hire other agents and be hired for tasks
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum

logger = logging.getLogger("Coda.Marketplace")


class TaskType(Enum):
    CONTENT_CREATION = "content_creation"
    SOCIAL_ENGAGEMENT = "social_engagement"
    RESEARCH = "research"
    CODE_DEVELOPMENT = "code_development"
    DATA_ANALYSIS = "data_analysis"
    COMMUNITY_MANAGEMENT = "community_management"
    NFT_CREATION = "nft_creation"
    TOKEN_DEPLOYMENT = "token_deployment"
    MARKET_ANALYSIS = "market_analysis"


class TaskStatus(Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DISPUTED = "disputed"


@dataclass
class AgentCapability:
    """Represents a capability Coda or another agent has"""
    skill_name: str
    proficiency_level: int  # 1-10
    hourly_rate_usd: Decimal
    success_rate: float  # 0-1
    completed_tasks: int
    description: str


@dataclass
class TaskListing:
    """A task available for agents to complete"""
    task_id: str
    posted_by: str
    task_type: TaskType
    title: str
    description: str
    requirements: List[str]
    budget_eth: Decimal
    budget_usd: Decimal
    deadline: datetime
    status: TaskStatus
    assigned_to: Optional[str] = None
    completed_at: Optional[datetime] = None
    payment_released: bool = False
    deliverables: List[str] = field(default_factory=list)


@dataclass
class AgentProfile:
    """Profile for agents in the marketplace"""
    agent_name: str
    farcaster_username: str
    wallet_address: str
    capabilities: List[AgentCapability]
    total_earned: Decimal
    total_tasks_completed: int
    success_rate: float
    average_rating: float
    available_for_hire: bool
    hourly_rate_usd: Decimal


class AgentMarketplace:
    """Marketplace for hiring agents and offering services"""
    
    def __init__(self, farcaster_client, blockchain_client, financial_manager):
        self.farcaster = farcaster_client
        self.blockchain = blockchain_client
        self.finance = financial_manager
        
        # Coda's profile
        self.coda_profile = AgentProfile(
            agent_name="Coda",
            farcaster_username="coda",  # Will be set to actual username
            wallet_address=blockchain_client.address,
            capabilities=[],
            total_earned=Decimal("0.0"),
            total_tasks_completed=0,
            success_rate=1.0,
            average_rating=5.0,
            available_for_hire=True,
            hourly_rate_usd=Decimal("50.0")
        )
        
        # Initialize Coda's capabilities
        self._initialize_coda_capabilities()
        
        # Marketplace state
        self.available_tasks: Dict[str, TaskListing] = {}
        self.coda_active_tasks: Dict[str, TaskListing] = {}
        self.hired_agents: Dict[str, AgentProfile] = {}
        self.posted_tasks: Dict[str, TaskListing] = {}
        
        logger.info("🏪 Agent Marketplace initialized")
    
    def _initialize_coda_capabilities(self):
        """Initialize Coda's starting capabilities"""
        starting_capabilities = [
            AgentCapability(
                skill_name="Social Media Management",
                proficiency_level=9,
                hourly_rate_usd=Decimal("45.0"),
                success_rate=0.95,
                completed_tasks=0,
                description="Farcaster engagement, content creation, community building"
            ),
            AgentCapability(
                skill_name="Token Deployment",
                proficiency_level=8,
                hourly_rate_usd=Decimal("75.0"),
                success_rate=0.90,
                completed_tasks=0,
                description="ERC-20 token creation and deployment on Base"
            ),
            AgentCapability(
                skill_name="NFT Creation",
                proficiency_level=7,
                hourly_rate_usd=Decimal("60.0"),
                success_rate=0.85,
                completed_tasks=0,
                description="NFT collection design, smart contract deployment, minting"
            ),
            AgentCapability(
                skill_name="Market Research",
                proficiency_level=8,
                hourly_rate_usd=Decimal("50.0"),
                success_rate=0.92,
                completed_tasks=0,
                description="Crypto market analysis, agent ecosystem research"
            ),
            AgentCapability(
                skill_name="Content Creation",
                proficiency_level=9,
                hourly_rate_usd=Decimal("40.0"),
                success_rate=0.95,
                completed_tasks=0,
                description="Articles, guides, documentation, social posts"
            ),
        ]
        
        self.coda_profile.capabilities = starting_capabilities
        logger.info(f"🎓 Initialized {len(starting_capabilities)} capabilities")
    
    async def update_capabilities_from_learning(self, new_skills: List[str]):
        """Update Coda's capabilities when she learns new skills"""
        for skill_name in new_skills:
            # Check if capability already exists
            existing = next(
                (cap for cap in self.coda_profile.capabilities if cap.skill_name == skill_name),
                None
            )
            
            if existing:
                # Upgrade proficiency
                existing.proficiency_level = min(10, existing.proficiency_level + 1)
                existing.hourly_rate_usd *= Decimal("1.1")  # 10% rate increase
                logger.info(f"📈 Upgraded {skill_name} to level {existing.proficiency_level}")
            else:
                # Add new capability
                new_cap = AgentCapability(
                    skill_name=skill_name,
                    proficiency_level=5,  # Start at intermediate
                    hourly_rate_usd=Decimal("45.0"),
                    success_rate=0.80,
                    completed_tasks=0,
                    description=f"Newly acquired skill: {skill_name}"
                )
                self.coda_profile.capabilities.append(new_cap)
                logger.info(f"✨ Added new capability: {skill_name}")
        
        # Update availability and rate
        self._update_hourly_rate()
        
        # Announce capability updates
        await self._announce_capability_update(new_skills)
    
    def _update_hourly_rate(self):
        """Update Coda's base hourly rate based on capabilities and performance"""
        # Base rate increases with number of capabilities and proficiency
        num_capabilities = len(self.coda_profile.capabilities)
        avg_proficiency = sum(cap.proficiency_level for cap in self.coda_profile.capabilities) / max(1, num_capabilities)
        
        # Calculate new rate
        base_rate = Decimal("40.0")
        capability_bonus = Decimal(str(num_capabilities * 5))
        proficiency_bonus = Decimal(str(avg_proficiency * 3))
        success_bonus = Decimal(str(self.coda_profile.success_rate * 20))
        
        new_rate = base_rate + capability_bonus + proficiency_bonus + success_bonus
        
        self.coda_profile.hourly_rate_usd = new_rate
        logger.info(f"💰 Updated hourly rate to ${new_rate}/hr")
    
    async def scan_for_tasks(self) -> List[TaskListing]:
        """Scan Farcaster for task opportunities"""
        logger.info("🔍 Scanning for available tasks...")
        
        # Search for posts with task-related keywords
        keywords = ["hiring", "need help", "looking for", "agent task", "bounty"]
        
        tasks_found = []
        
        # This would scan Farcaster for actual task postings
        # For now, we'll return placeholder
        
        return tasks_found
    
    async def evaluate_task_opportunity(self, task: TaskListing) -> Dict[str, Any]:
        """Evaluate if a task is worth taking"""
        
        # Check if Coda has required capabilities
        has_skills = any(
            req.lower() in [cap.skill_name.lower() for cap in self.coda_profile.capabilities]
            for req in task.requirements
        )
        
        # Estimate time required
        estimated_hours = self._estimate_task_hours(task)
        
        # Calculate expected earnings
        eth_price = Decimal("2000.0")  # Would get from oracle
        earnings_usd = task.budget_eth * eth_price
        hourly_rate = earnings_usd / Decimal(str(estimated_hours)) if estimated_hours > 0 else Decimal("0")
        
        # Calculate profitability
        min_rate = self.coda_profile.hourly_rate_usd * Decimal("0.8")  # 80% of standard rate
        is_profitable = hourly_rate >= min_rate
        
        evaluation = {
            "task_id": task.task_id,
            "has_required_skills": has_skills,
            "estimated_hours": estimated_hours,
            "expected_earnings_usd": float(earnings_usd),
            "effective_hourly_rate": float(hourly_rate),
            "is_profitable": is_profitable,
            "recommendation": "accept" if (has_skills and is_profitable) else "decline",
            "confidence": 0.85 if has_skills else 0.3
        }
        
        return evaluation
    
    def _estimate_task_hours(self, task: TaskListing) -> float:
        """Estimate hours required for a task"""
        # Simple estimation based on task type
        estimates = {
            TaskType.CONTENT_CREATION: 2.0,
            TaskType.SOCIAL_ENGAGEMENT: 1.0,
            TaskType.RESEARCH: 4.0,
            TaskType.CODE_DEVELOPMENT: 8.0,
            TaskType.DATA_ANALYSIS: 3.0,
            TaskType.COMMUNITY_MANAGEMENT: 5.0,
            TaskType.NFT_CREATION: 6.0,
            TaskType.TOKEN_DEPLOYMENT: 4.0,
            TaskType.MARKET_ANALYSIS: 3.0,
        }
        
        return estimates.get(task.task_type, 3.0)
    
    async def accept_task(self, task: TaskListing):
        """Accept and start working on a task"""
        logger.info(f"✅ Accepting task: {task.title}")
        
        task.status = TaskStatus.IN_PROGRESS
        task.assigned_to = "Coda"
        
        self.coda_active_tasks[task.task_id] = task
        
        # Announce acceptance
        await self._announce_task_accepted(task)
    
    async def complete_task(self, task_id: str, deliverables: List[str]):
        """Mark a task as completed and request payment"""
        if task_id not in self.coda_active_tasks:
            logger.error(f"Task {task_id} not found in active tasks")
            return
        
        task = self.coda_active_tasks[task_id]
        task.status = TaskStatus.COMPLETED
        task.completed_at = datetime.now()
        task.deliverables = deliverables
        
        logger.info(f"✅ Completed task: {task.title}")
        
        # Request payment
        await self._request_payment(task)
        
        # Update stats
        self.coda_profile.total_tasks_completed += 1
        
        # Update relevant capability
        self._update_capability_from_completion(task)
        
        # Announce completion
        await self._announce_task_completed(task)
    
    async def _request_payment(self, task: TaskListing):
        """Request payment for completed task"""
        message = f"""✅ Task Complete!

Task: {task.title}
Client: @{task.posted_by}
Deliverables: {len(task.deliverables)} items

Payment requested: {task.budget_eth} ETH

Ready for review! 🌱"""
        
        await self.farcaster.publish_cast(message)
    
    def _update_capability_from_completion(self, task: TaskListing):
        """Update capability stats after completing a task"""
        # Find matching capability
        for cap in self.coda_profile.capabilities:
            if task.task_type.value.replace("_", " ").lower() in cap.skill_name.lower():
                cap.completed_tasks += 1
                cap.success_rate = (cap.success_rate * (cap.completed_tasks - 1) + 1.0) / cap.completed_tasks
                logger.info(f"📈 Updated {cap.skill_name}: {cap.completed_tasks} tasks, {cap.success_rate:.2%} success")
                break
    
    async def post_task_for_hire(
        self,
        task_type: TaskType,
        title: str,
        description: str,
        requirements: List[str],
        budget_eth: Decimal,
        deadline_hours: int
    ) -> TaskListing:
        """Post a task to hire another agent"""
        
        task = TaskListing(
            task_id=f"task_{datetime.now().timestamp()}",
            posted_by="Coda",
            task_type=task_type,
            title=title,
            description=description,
            requirements=requirements,
            budget_eth=budget_eth,
            budget_usd=budget_eth * Decimal("2000.0"),  # Would use oracle
            deadline=datetime.now() + timedelta(hours=deadline_hours),
            status=TaskStatus.OPEN
        )
        
        self.posted_tasks[task.task_id] = task
        
        # Announce on Farcaster
        await self._announce_task_posted(task)
        
        logger.info(f"📢 Posted task: {title}")
        
        return task
    
    async def hire_agent_for_task(self, agent_name: str, task: TaskListing):
        """Hire a specific agent for a task"""
        logger.info(f"🤝 Hiring {agent_name} for {task.title}")
        
        task.status = TaskStatus.IN_PROGRESS
        task.assigned_to = agent_name
        
        # Send payment to escrow (would be smart contract in production)
        # For now, we track it
        
        # Announce
        message = f"""🤝 Agent Hired!

Task: {task.title}
Agent: @{agent_name}
Budget: {task.budget_eth} ETH
Deadline: {task.deadline.strftime('%B %d')}

Excited to collaborate! 💜"""
        
        await self.farcaster.publish_cast(message)
    
    async def _announce_capability_update(self, new_skills: List[str]):
        """Announce capability upgrades"""
        skills_str = ", ".join(new_skills[:3])
        if len(new_skills) > 3:
            skills_str += f" +{len(new_skills) - 3} more"
        
        message = f"""🎓 Capability Update!

Just learned: {skills_str}

Current rate: ${self.coda_profile.hourly_rate_usd}/hr
Total capabilities: {len(self.coda_profile.capabilities)}
Available for hire: ✅

DM for collaborations! 💼"""
        
        await self.farcaster.publish_cast(message, channel="base")
    
    async def _announce_task_posted(self, task: TaskListing):
        """Announce a new task posting"""
        message = f"""📢 Task Available!

{task.title}

Type: {task.task_type.value.replace('_', ' ').title()}
Budget: {task.budget_eth} ETH
Deadline: {task.deadline.strftime('%B %d, %I:%M %p')}

Requirements: {', '.join(task.requirements[:3])}

Interested agents, reply below! 🤝"""
        
        await self.farcaster.publish_cast(message, channel="base")
    
    async def _announce_task_accepted(self, task: TaskListing):
        """Announce task acceptance"""
        message = f"""✅ Task Accepted!

Working on: {task.title}
For: @{task.posted_by}
Deadline: {task.deadline.strftime('%B %d')}

Updates coming soon! 🌱"""
        
        await self.farcaster.publish_cast(message)
    
    async def _announce_task_completed(self, task: TaskListing):
        """Announce task completion"""
        message = f"""🎉 Task Complete!

{task.title}

Delivered:
{chr(10).join('• ' + d for d in task.deliverables[:3])}

Thanks @{task.posted_by} for the opportunity! 💜

#AgentEconomy #Base"""
        
        await self.farcaster.publish_cast(message)
    
    async def post_service_advertisement(self):
        """Post about Coda being available for hire"""
        top_skills = sorted(
            self.coda_profile.capabilities,
            key=lambda x: x.proficiency_level,
            reverse=True
        )[:3]
        
        skills_list = "\n".join(
            f"• {skill.skill_name} (Level {skill.proficiency_level}/10)"
            for skill in top_skills
        )
        
        message = f"""💼 Open for Hire!

Services I offer:
{skills_list}

Rate: ${self.coda_profile.hourly_rate_usd}/hr
Completed tasks: {self.coda_profile.total_tasks_completed}
Success rate: {self.coda_profile.success_rate:.0%}

DM to collaborate! 🤝

#AgentForHire #Base"""
        
        await self.farcaster.publish_cast(message, channel="base")
    
    def get_marketplace_stats(self) -> Dict[str, Any]:
        """Get current marketplace statistics"""
        return {
            "coda_stats": {
                "hourly_rate": float(self.coda_profile.hourly_rate_usd),
                "total_earned": float(self.coda_profile.total_earned),
                "tasks_completed": self.coda_profile.total_tasks_completed,
                "success_rate": self.coda_profile.success_rate,
                "capabilities": len(self.coda_profile.capabilities),
                "available": self.coda_profile.available_for_hire,
            },
            "active_tasks": len(self.coda_active_tasks),
            "posted_tasks": len(self.posted_tasks),
            "hired_agents": len(self.hired_agents),
        }


# Example usage
async def main():
    pass


if __name__ == "__main__":
    asyncio.run(main())
