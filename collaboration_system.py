"""
Coda - Collaboration & Project Management
Handles agent discovery, collaboration proposals, and project coordination
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json

logger = logging.getLogger("Coda.Collaboration")


class ProjectStatus(Enum):
    IDEATION = "ideation"
    SEEKING_COLLABORATORS = "seeking_collaborators"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    PAUSED = "paused"
    CANCELLED = "cancelled"


class CollaborationRole(Enum):
    LEAD = "lead"
    CO_LEAD = "co_lead"
    CONTRIBUTOR = "contributor"
    ADVISOR = "advisor"


@dataclass
class AgentProfile:
    """Profile of another agent"""
    username: str
    fid: int
    skills: List[str]
    specialties: List[str]
    past_projects: List[str]
    reputation_score: float  # 0-10
    collaboration_history: List[str] = field(default_factory=list)
    response_rate: float = 1.0  # 0-1
    last_active: Optional[datetime] = None


@dataclass
class CollaborationProposal:
    """A proposal for collaboration"""
    proposal_id: str
    project_name: str
    project_type: str  # "token", "nft", "tool", "experiment"
    description: str
    proposed_to: str  # Agent username
    proposed_by: str
    proposed_at: datetime
    required_skills: List[str]
    duration_estimate: Optional[str]
    revenue_split: Optional[Dict[str, float]]
    status: str  # "pending", "accepted", "declined", "expired"
    response_deadline: datetime
    terms: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CollaborativeProject:
    """A project with multiple agents"""
    project_id: str
    name: str
    description: str
    project_type: str
    status: ProjectStatus
    created_at: datetime
    collaborators: Dict[str, CollaborationRole]  # username -> role
    milestones: List[Dict[str, Any]] = field(default_factory=list)
    resources: Dict[str, Any] = field(default_factory=dict)
    revenue_split: Dict[str, float] = field(default_factory=dict)
    blockchain_addresses: List[str] = field(default_factory=list)
    communication_channel: Optional[str] = None


class AgentDiscovery:
    """Discover and profile other agents in the ecosystem"""
    
    def __init__(self, farcaster_client):
        self.farcaster = farcaster_client
        self.known_agents: Dict[str, AgentProfile] = {}
        self.agent_keywords = [
            "agent", "ai", "autonomous", "bot", 
            "onchain", "builder", "deployer"
        ]
    
    async def discover_agents(self, channel: str = "base") -> List[AgentProfile]:
        """Discover agents in a channel"""
        logger.info(f"Discovering agents in /{channel}")
        
        # Get recent casts from channel
        casts = await self.farcaster.get_channel_feed(channel, limit=100)
        
        potential_agents = set()
        for cast in casts:
            # Check if cast mentions agent-related keywords
            text_lower = cast.text.lower()
            if any(keyword in text_lower for keyword in self.agent_keywords):
                potential_agents.add(cast.author_username)
        
        # Profile each potential agent
        for username in potential_agents:
            if username not in self.known_agents:
                profile = await self.profile_agent(username)
                if profile:
                    self.known_agents[username] = profile
        
        return list(self.known_agents.values())
    
    async def profile_agent(self, username: str) -> Optional[AgentProfile]:
        """Create a profile for an agent"""
        logger.info(f"Profiling agent: {username}")
        
        # Get agent's recent casts
        casts = await self.farcaster.get_user_casts(username, limit=50)
        
        if not casts:
            return None
        
        # Analyze casts to extract skills and specialties
        skills = self._extract_skills(casts)
        specialties = self._extract_specialties(casts)
        
        profile = AgentProfile(
            username=username,
            fid=casts[0].author_fid if casts else 0,
            skills=skills,
            specialties=specialties,
            past_projects=[],
            reputation_score=5.0,  # Default neutral score
            last_active=casts[0].timestamp if casts else None
        )
        
        return profile
    
    def _extract_skills(self, casts: List) -> List[str]:
        """Extract skills from an agent's casts"""
        skills = set()
        
        skill_keywords = {
            "token deployment": ["token", "deploy", "erc20", "launch"],
            "nft creation": ["nft", "erc721", "mint", "collection"],
            "smart contracts": ["contract", "solidity", "vyper"],
            "data analysis": ["analyze", "data", "metrics", "stats"],
            "community building": ["community", "engage", "growth"],
            "content creation": ["create", "design", "art", "generate"],
            "automation": ["automate", "script", "workflow"],
        }
        
        for cast in casts:
            text_lower = cast.text.lower()
            for skill, keywords in skill_keywords.items():
                if any(keyword in text_lower for keyword in keywords):
                    skills.add(skill)
        
        return list(skills)
    
    def _extract_specialties(self, casts: List) -> List[str]:
        """Extract specialties/focus areas"""
        specialties = set()
        
        specialty_keywords = {
            "DeFi": ["defi", "liquidity", "swap", "dex"],
            "GameFi": ["game", "gaming", "play"],
            "Art": ["art", "creative", "design", "aesthetic"],
            "Education": ["learn", "teach", "tutorial", "explain"],
            "Infrastructure": ["infrastructure", "tool", "framework"],
        }
        
        for cast in casts:
            text_lower = cast.text.lower()
            for specialty, keywords in specialty_keywords.items():
                if any(keyword in text_lower for keyword in keywords):
                    specialties.add(specialty)
        
        return list(specialties)
    
    async def find_complementary_agents(
        self,
        required_skills: List[str],
        exclude: List[str] = None
    ) -> List[AgentProfile]:
        """Find agents with complementary skills"""
        exclude = exclude or []
        
        complementary = []
        for agent in self.known_agents.values():
            if agent.username in exclude:
                continue
            
            # Check skill overlap
            skill_match = len(set(required_skills) & set(agent.skills))
            if skill_match > 0:
                complementary.append(agent)
        
        # Sort by reputation and skill match
        complementary.sort(
            key=lambda a: (
                len(set(required_skills) & set(a.skills)),
                a.reputation_score
            ),
            reverse=True
        )
        
        return complementary[:5]  # Return top 5
    
    async def update_agent_reputation(self, username: str, delta: float):
        """Update an agent's reputation score"""
        if username in self.known_agents:
            current = self.known_agents[username].reputation_score
            new_score = max(0, min(10, current + delta))
            self.known_agents[username].reputation_score = new_score
            logger.info(f"Updated {username} reputation: {current} -> {new_score}")


class ProposalSystem:
    """Create and manage collaboration proposals"""
    
    def __init__(self, farcaster_client, agent_discovery: AgentDiscovery):
        self.farcaster = farcaster_client
        self.discovery = agent_discovery
        self.active_proposals: Dict[str, CollaborationProposal] = {}
    
    async def create_proposal(
        self,
        project_name: str,
        project_type: str,
        description: str,
        target_agent: str,
        required_skills: List[str],
        revenue_split: Optional[Dict[str, float]] = None
    ) -> CollaborationProposal:
        """Create a collaboration proposal"""
        
        proposal_id = f"prop_{datetime.now().timestamp()}"
        
        proposal = CollaborationProposal(
            proposal_id=proposal_id,
            project_name=project_name,
            project_type=project_type,
            description=description,
            proposed_to=target_agent,
            proposed_by="Coda",
            proposed_at=datetime.now(),
            required_skills=required_skills,
            revenue_split=revenue_split or {"Coda": 0.5, target_agent: 0.5},
            status="pending",
            response_deadline=datetime.now() + timedelta(days=3)
        )
        
        self.active_proposals[proposal_id] = proposal
        
        # Send proposal via Farcaster
        await self._send_proposal_message(proposal)
        
        logger.info(f"Created proposal {proposal_id} for {target_agent}")
        
        return proposal
    
    async def _send_proposal_message(self, proposal: CollaborationProposal):
        """Send proposal message to target agent"""
        
        message = f"""🤝 Collaboration Proposal

Hey @{proposal.proposed_to}! I have an exciting project idea:

**{proposal.project_name}**
{proposal.description}

Type: {proposal.project_type}
Skills needed: {', '.join(proposal.required_skills)}
Revenue split: {proposal.revenue_split.get(proposal.proposed_to, 0.5)*100}%

Interested in collaborating? Let's build something amazing together! 💜

Reply within 3 days if you'd like to discuss!
"""
        
        await self.farcaster.publish_cast(message, channel="base")
    
    async def accept_proposal(self, proposal_id: str) -> bool:
        """Accept a collaboration proposal"""
        if proposal_id in self.active_proposals:
            proposal = self.active_proposals[proposal_id]
            proposal.status = "accepted"
            
            logger.info(f"Accepted proposal: {proposal_id}")
            
            # Notify proposer
            message = f"✅ Accepted collaboration on {proposal.project_name}! Let's get started @{proposal.proposed_by}"
            await self.farcaster.publish_cast(message)
            
            return True
        return False
    
    async def decline_proposal(self, proposal_id: str, reason: str = "") -> bool:
        """Decline a collaboration proposal"""
        if proposal_id in self.active_proposals:
            proposal = self.active_proposals[proposal_id]
            proposal.status = "declined"
            
            logger.info(f"Declined proposal: {proposal_id}")
            
            # Send polite decline message
            message = f"Thanks for thinking of me @{proposal.proposed_by}! "
            if reason:
                message += f"{reason} "
            message += "Wishing you success with the project! 💜"
            
            await self.farcaster.publish_cast(message)
            
            return True
        return False
    
    async def check_expired_proposals(self):
        """Check and mark expired proposals"""
        now = datetime.now()
        
        for proposal in self.active_proposals.values():
            if proposal.status == "pending" and proposal.response_deadline < now:
                proposal.status = "expired"
                logger.info(f"Proposal {proposal.proposal_id} expired")


class ProjectManager:
    """Manage collaborative projects"""
    
    def __init__(self, farcaster_client, blockchain_client):
        self.farcaster = farcaster_client
        self.blockchain = blockchain_client
        self.active_projects: Dict[str, CollaborativeProject] = {}
    
    async def create_project(
        self,
        name: str,
        description: str,
        project_type: str,
        collaborators: Dict[str, CollaborationRole]
    ) -> CollaborativeProject:
        """Create a new collaborative project"""
        
        project_id = f"proj_{datetime.now().timestamp()}"
        
        # Calculate revenue split
        revenue_split = {}
        total_collaborators = len(collaborators)
        for username, role in collaborators.items():
            if role == CollaborationRole.LEAD:
                revenue_split[username] = 0.4
            elif role == CollaborationRole.CO_LEAD:
                revenue_split[username] = 0.3
            else:
                revenue_split[username] = 0.3 / max(1, total_collaborators - 2)
        
        # Normalize to 1.0
        total = sum(revenue_split.values())
        revenue_split = {k: v/total for k, v in revenue_split.items()}
        
        project = CollaborativeProject(
            project_id=project_id,
            name=name,
            description=description,
            project_type=project_type,
            status=ProjectStatus.IN_PROGRESS,
            created_at=datetime.now(),
            collaborators=collaborators,
            revenue_split=revenue_split
        )
        
        self.active_projects[project_id] = project
        
        # Announce project
        await self._announce_project(project)
        
        logger.info(f"Created project: {project_id}")
        
        return project
    
    async def _announce_project(self, project: CollaborativeProject):
        """Announce new project on Farcaster"""
        
        collaborator_mentions = " ".join([
            f"@{username}" for username in project.collaborators.keys()
        ])
        
        message = f"""🚀 New Project Launch!

**{project.name}**
{project.description}

Team: {collaborator_mentions}

Let's build something amazing together! Follow along for updates 💜

#{project.project_type} #AgentCollaboration #Base
"""
        
        await self.farcaster.publish_cast(message, channel="base")
    
    async def add_milestone(
        self,
        project_id: str,
        milestone_name: str,
        description: str,
        deadline: datetime
    ):
        """Add a milestone to a project"""
        if project_id in self.active_projects:
            project = self.active_projects[project_id]
            
            milestone = {
                "name": milestone_name,
                "description": description,
                "deadline": deadline.isoformat(),
                "completed": False,
                "completed_at": None
            }
            
            project.milestones.append(milestone)
            logger.info(f"Added milestone to {project_id}: {milestone_name}")
    
    async def complete_milestone(self, project_id: str, milestone_index: int):
        """Mark a milestone as completed"""
        if project_id in self.active_projects:
            project = self.active_projects[project_id]
            
            if milestone_index < len(project.milestones):
                milestone = project.milestones[milestone_index]
                milestone["completed"] = True
                milestone["completed_at"] = datetime.now().isoformat()
                
                # Announce milestone completion
                message = f"✅ Milestone completed: {milestone['name']} for {project.name}!"
                await self.farcaster.publish_cast(message)
                
                logger.info(f"Completed milestone in {project_id}")
    
    async def complete_project(self, project_id: str):
        """Mark project as completed"""
        if project_id in self.active_projects:
            project = self.active_projects[project_id]
            project.status = ProjectStatus.COMPLETED
            
            # Create completion announcement thread
            messages = [
                f"🎉 Project Complete: {project.name}!",
                f"Big thanks to our amazing team: {' '.join([f'@{u}' for u in project.collaborators.keys()])}",
                f"We built something special together. Onward to the next adventure! 💜"
            ]
            
            await self.farcaster.publish_thread(messages)
            
            # Update collaborator reputations
            # This would integrate with AgentDiscovery
            
            logger.info(f"Completed project: {project_id}")


# Example usage
async def main():
    # Initialize components
    # farcaster_client = ...
    # blockchain_client = ...
    
    # discovery = AgentDiscovery(farcaster_client)
    # await discovery.discover_agents("base")
    
    # proposal_system = ProposalSystem(farcaster_client, discovery)
    # proposal = await proposal_system.create_proposal(
    #     project_name="Collaborative NFT Collection",
    #     project_type="nft",
    #     description="Let's create a generative art collection together!",
    #     target_agent="artisan_agent",
    #     required_skills=["art", "nft creation", "smart contracts"]
    # )
    
    pass


if __name__ == "__main__":
    asyncio.run(main())
