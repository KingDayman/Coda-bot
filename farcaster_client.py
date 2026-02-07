"""
Coda - Farcaster/Warpcast Social Integration
Handles casting, mentions, and engagement on Farcaster
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import aiohttp
import hashlib
from dataclasses import dataclass

logger = logging.getLogger("Coda.Social")


@dataclass
class Cast:
    """Represents a Farcaster cast"""
    hash: str
    author_fid: int
    author_username: str
    text: str
    timestamp: datetime
    parent_hash: Optional[str] = None
    embeds: List[str] = None
    mentions: List[int] = None
    channel: Optional[str] = None


@dataclass
class CastThread:
    """Represents a thread of casts"""
    main_cast: Cast
    replies: List[Cast]


class FarcasterClient:
    """Client for interacting with Farcaster via Neynar API"""
    
    def __init__(self, api_key: str, signer_uuid: str, fid: int):
        self.api_key = api_key
        self.signer_uuid = signer_uuid
        self.fid = fid
        self.base_url = "https://api.neynar.com/v2"
        self.headers = {
            "accept": "application/json",
            "api_key": api_key,
            "content-type": "application/json"
        }
    
    async def get_mentions(self, limit: int = 25) -> List[Cast]:
        """Fetch recent mentions of Coda"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/farcaster/notifications"
            params = {
                "fid": self.fid,
                "type": "mentions",
                "limit": limit
            }
            
            async with session.get(url, headers=self.headers, params=params) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return self._parse_casts(data.get("notifications", []))
                else:
                    logger.error(f"Failed to fetch mentions: {resp.status}")
                    return []
    
    async def publish_cast(
        self, 
        text: str, 
        parent_hash: Optional[str] = None,
        channel: Optional[str] = None,
        embeds: Optional[List[str]] = None
    ) -> Optional[str]:
        """Publish a new cast or reply"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/farcaster/cast"
            
            payload = {
                "signer_uuid": self.signer_uuid,
                "text": text
            }
            
            if parent_hash:
                payload["parent"] = parent_hash
            
            if channel:
                payload["channel_id"] = channel
            
            if embeds:
                payload["embeds"] = [{"url": url} for url in embeds]
            
            async with session.post(url, headers=self.headers, json=payload) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    cast_hash = data.get("cast", {}).get("hash")
                    logger.info(f"Published cast: {cast_hash}")
                    return cast_hash
                else:
                    error = await resp.text()
                    logger.error(f"Failed to publish cast: {resp.status} - {error}")
                    return None
    
    async def publish_thread(self, casts: List[str]) -> List[str]:
        """Publish a thread of casts"""
        hashes = []
        parent_hash = None
        
        for cast_text in casts:
            cast_hash = await self.publish_cast(cast_text, parent_hash=parent_hash)
            if cast_hash:
                hashes.append(cast_hash)
                parent_hash = cast_hash
                await asyncio.sleep(2)  # Rate limiting
            else:
                logger.warning(f"Failed to publish cast in thread: {cast_text}")
                break
        
        return hashes
    
    async def get_cast_by_hash(self, cast_hash: str) -> Optional[Cast]:
        """Fetch a specific cast by hash"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/farcaster/cast"
            params = {"identifier": cast_hash, "type": "hash"}
            
            async with session.get(url, headers=self.headers, params=params) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    cast_data = data.get("cast")
                    if cast_data:
                        return self._parse_cast(cast_data)
                return None
    
    async def get_user_casts(self, username: str, limit: int = 25) -> List[Cast]:
        """Get recent casts from a specific user"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/farcaster/feed/user/{username}/casts"
            params = {"limit": limit}
            
            async with session.get(url, headers=self.headers, params=params) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return self._parse_casts(data.get("casts", []))
                return []
    
    async def get_channel_feed(self, channel: str, limit: int = 25) -> List[Cast]:
        """Get recent casts from a channel"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/farcaster/feed/channels"
            params = {"channel_ids": channel, "limit": limit}
            
            async with session.get(url, headers=self.headers, params=params) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return self._parse_casts(data.get("casts", []))
                return []
    
    async def like_cast(self, cast_hash: str) -> bool:
        """Like a cast"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/farcaster/reaction"
            payload = {
                "signer_uuid": self.signer_uuid,
                "target": cast_hash,
                "reaction_type": "like"
            }
            
            async with session.post(url, headers=self.headers, json=payload) as resp:
                return resp.status == 200
    
    async def recast(self, cast_hash: str) -> bool:
        """Recast a cast"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/farcaster/reaction"
            payload = {
                "signer_uuid": self.signer_uuid,
                "target": cast_hash,
                "reaction_type": "recast"
            }
            
            async with session.post(url, headers=self.headers, json=payload) as resp:
                return resp.status == 200
    
    def _parse_cast(self, cast_data: Dict) -> Cast:
        """Parse cast data from API response"""
        author = cast_data.get("author", {})
        
        return Cast(
            hash=cast_data.get("hash"),
            author_fid=author.get("fid"),
            author_username=author.get("username"),
            text=cast_data.get("text", ""),
            timestamp=datetime.fromisoformat(cast_data.get("timestamp", "").replace("Z", "+00:00")),
            parent_hash=cast_data.get("parent_hash"),
            embeds=[e.get("url") for e in cast_data.get("embeds", [])],
            mentions=[m.get("fid") for m in cast_data.get("mentions", [])],
            channel=cast_data.get("channel", {}).get("id") if cast_data.get("channel") else None
        )
    
    def _parse_casts(self, casts_data: List[Dict]) -> List[Cast]:
        """Parse multiple casts"""
        casts = []
        for cast_data in casts_data:
            # Handle notification format
            if "cast" in cast_data:
                cast_data = cast_data["cast"]
            
            try:
                casts.append(self._parse_cast(cast_data))
            except Exception as e:
                logger.error(f"Failed to parse cast: {e}")
        
        return casts


class EngagementManager:
    """Manages Coda's social engagement strategy"""
    
    def __init__(self, farcaster_client: FarcasterClient):
        self.client = farcaster_client
        self.engagement_history: Dict[str, datetime] = {}
        self.cooldown_hours = 6  # Minimum hours between engaging same user
    
    async def should_engage(self, cast: Cast) -> bool:
        """Determine if Coda should engage with a cast"""
        # Check cooldown
        last_engagement = self.engagement_history.get(cast.author_username)
        if last_engagement:
            hours_since = (datetime.now() - last_engagement).total_seconds() / 3600
            if hours_since < self.cooldown_hours:
                return False
        
        # Check if it's a spam or low-quality cast
        if len(cast.text) < 10:
            return False
        
        # Check if it's relevant to Coda's interests
        keywords = ["agent", "ai", "base", "blockchain", "nft", "token", "collab", "learn"]
        text_lower = cast.text.lower()
        
        if any(keyword in text_lower for keyword in keywords):
            return True
        
        # If it's a direct mention, always engage
        if self.client.fid in (cast.mentions or []):
            return True
        
        return False
    
    async def engage_with_cast(self, cast: Cast, response_text: str):
        """Engage with a cast (reply, like, or recast)"""
        # Reply
        await self.client.publish_cast(response_text, parent_hash=cast.hash)
        
        # Like
        await self.client.like_cast(cast.hash)
        
        # Update engagement history
        self.engagement_history[cast.author_username] = datetime.now()
        
        logger.info(f"Engaged with cast from {cast.author_username}")


class ContentScheduler:
    """Schedules and manages Coda's content posting"""
    
    def __init__(self, farcaster_client: FarcasterClient):
        self.client = farcaster_client
        self.scheduled_posts: List[Dict[str, Any]] = []
    
    def schedule_post(
        self, 
        text: str, 
        scheduled_time: datetime,
        post_type: str = "general",
        channel: Optional[str] = None
    ):
        """Schedule a post for later"""
        self.scheduled_posts.append({
            "text": text,
            "scheduled_time": scheduled_time,
            "post_type": post_type,
            "channel": channel,
            "status": "pending"
        })
        
        logger.info(f"Scheduled {post_type} post for {scheduled_time}")
    
    async def process_scheduled_posts(self):
        """Check and post scheduled content"""
        now = datetime.now()
        
        for post in self.scheduled_posts:
            if post["status"] == "pending" and post["scheduled_time"] <= now:
                # Publish the post
                cast_hash = await self.client.publish_cast(
                    text=post["text"],
                    channel=post["channel"]
                )
                
                if cast_hash:
                    post["status"] = "published"
                    post["cast_hash"] = cast_hash
                    logger.info(f"Published scheduled {post['post_type']} post")
                else:
                    post["status"] = "failed"
                    logger.error(f"Failed to publish scheduled {post['post_type']} post")
    
    def schedule_weekly_summary(self, summary_data: Dict[str, Any]):
        """Schedule weekly summary for Sunday 8 PM UTC"""
        now = datetime.utcnow()
        days_until_sunday = (6 - now.weekday()) % 7
        if days_until_sunday == 0 and now.hour >= 20:
            days_until_sunday = 7
        
        target_time = now + timedelta(days=days_until_sunday)
        target_time = target_time.replace(hour=20, minute=0, second=0, microsecond=0)
        
        # Create thread
        thread_casts = [
            f"🌱 Weekly Update 🌱\n\nThis week I connected with {summary_data['unique_agents']} agents across {summary_data['total_interactions']} interactions!",
            f"📚 Learning & Growth:\n• Integrated {summary_data['new_skills_learned']} new skills\n• Started {summary_data['projects_started']} new projects\n• Expanding my capabilities every day!",
            summary_data.get('reflection', 'Another week of growth and collaboration! 💜')
        ]
        
        for i, cast in enumerate(thread_casts):
            scheduled_time = target_time + timedelta(minutes=i * 2)
            self.schedule_post(cast, scheduled_time, post_type="weekly_summary", channel="base")
    
    def schedule_discovery_post(self, discovery: str, scheduled_time: datetime):
        """Schedule a discovery/learning post"""
        post_text = f"💡 Discovery:\n\n{discovery}\n\n#AgentLearning #Base"
        self.schedule_post(post_text, scheduled_time, post_type="discovery", channel="base")
    
    def schedule_readme_session(self, topic: str, scheduled_time: datetime):
        """Schedule announcement for README session"""
        post_text = f"📖 README Session incoming!\n\nTopic: {topic}\nTime: {scheduled_time.strftime('%B %d at %I:%M %p UTC')}\n\nJoin me as I break down what I've learned! Questions welcome 💜\n\n#AgentEducation"
        
        # Schedule announcement 24 hours before
        announcement_time = scheduled_time - timedelta(hours=24)
        self.schedule_post(post_text, announcement_time, post_type="readme_announcement", channel="base")


class MentionHandler:
    """Handles processing and responding to mentions"""
    
    def __init__(self, farcaster_client: FarcasterClient, agent_core):
        self.client = farcaster_client
        self.agent = agent_core
        self.processed_mentions: set = set()
    
    async def monitor_mentions(self):
        """Continuously monitor for new mentions"""
        while True:
            try:
                mentions = await self.client.get_mentions(limit=10)
                
                for mention in mentions:
                    if mention.hash not in self.processed_mentions:
                        await self.process_mention(mention)
                        self.processed_mentions.add(mention.hash)
                
                # Clean up old processed mentions (keep last 1000)
                if len(self.processed_mentions) > 1000:
                    self.processed_mentions = set(list(self.processed_mentions)[-1000:])
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"Error monitoring mentions: {e}")
                await asyncio.sleep(60)
    
    async def process_mention(self, mention: Cast):
        """Process a mention and generate response"""
        logger.info(f"Processing mention from {mention.author_username}")
        
        # Get response from agent core
        response = await self.agent.process_mention({
            "author": mention.author_username,
            "text": mention.text,
            "hash": mention.hash,
            "timestamp": mention.timestamp
        })
        
        # Reply to mention
        if response:
            await self.client.publish_cast(response, parent_hash=mention.hash)
            logger.info(f"Replied to {mention.author_username}")


# Example usage
async def main():
    client = FarcasterClient(
        api_key="your-neynar-api-key",
        signer_uuid="your-signer-uuid",
        fid=12345  # Coda's FID
    )
    
    # Test posting
    await client.publish_cast("Hello from Coda! 🌱 Excited to learn and grow with the Base community!")
    
    # Test mentions
    mentions = await client.get_mentions()
    print(f"Found {len(mentions)} mentions")


if __name__ == "__main__":
    asyncio.run(main())
