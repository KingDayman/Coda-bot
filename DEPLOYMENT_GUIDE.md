# Coda Agent - Deployment Guide

## Quick Start Guide

This guide will walk you through setting up and deploying Coda, your autonomous AI agent for Base and Farcaster.

---

## Prerequisites

### Required Accounts & API Keys

1. **Anthropic Account**
   - Sign up at https://console.anthropic.com
   - Generate an API key
   - Recommended model: Claude Sonnet 4

2. **Farcaster Account**
   - Create a Farcaster account at https://warpcast.com
   - Get your FID (Farcaster ID)
   - Set up via Neynar: https://neynar.com

3. **Neynar Account** (for Farcaster API)
   - Sign up at https://neynar.com
   - Create a project
   - Get API key
   - Create a signer for your account

4. **Base Wallet**
   - Create an Ethereum wallet (MetaMask recommended)
   - Bridge some ETH to Base network
   - **CRITICAL**: Keep private key secure!

5. **Database** (choose one)
   - PostgreSQL (recommended): Railway, Supabase, or self-hosted
   - SQLite for testing

6. **IPFS** (for NFT metadata)
   - Infura IPFS: https://infura.io
   - Or Pinata: https://pinata.cloud

---

## Installation Steps

### 1. Clone/Create Project

```bash
mkdir coda-agent
cd coda-agent

# Copy all the files we created:
# - coda_agent_core.py
# - farcaster_client.py
# - blockchain_client.py
# - collaboration_system.py
# - requirements.txt
# - .env.example
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your values
nano .env  # or use your preferred editor
```

**Important variables to set:**

```bash
# AI
ANTHROPIC_API_KEY=sk-ant-... (from Anthropic console)

# Farcaster
NEYNAR_API_KEY=... (from Neynar dashboard)
FARCASTER_SIGNER_UUID=... (from Neynar signer creation)
FARCASTER_FID=12345 (your Farcaster ID)

# Blockchain
BASE_RPC_URL=https://mainnet.base.org
PRIVATE_KEY=0x... (your wallet private key - KEEP SECRET!)

# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname
```

### 4. Set Up Database

```bash
# Create PostgreSQL database
createdb coda_db

# Or use a hosted solution:
# - Railway: https://railway.app
# - Supabase: https://supabase.com
# - Render: https://render.com
```

### 5. Initialize Database Schema

```python
# Create init_db.py
from sqlalchemy import create_engine
from coda_agent_core import Base
import os

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
Base.metadata.create_all(engine)
print("Database initialized!")
```

```bash
python init_db.py
```

---

## Neynar Setup (Farcaster Integration)

### Step 1: Create Neynar Account
1. Go to https://neynar.com
2. Sign up and create a new project
3. Copy your API key

### Step 2: Create Signer

```bash
# Use Neynar's API to create a signer for Coda
curl -X POST 'https://api.neynar.com/v2/farcaster/signer' \
  -H 'accept: application/json' \
  -H 'api_key: YOUR_NEYNAR_API_KEY'

# This returns a signer_uuid - save this!
```

### Step 3: Authorize Signer

1. Get the `signer_approval_url` from the response
2. Open URL in browser
3. Sign in with your Farcaster account
4. Approve the signer
5. Copy the `signer_uuid` to your `.env` file

---

## Base Blockchain Setup

### Step 1: Get Base ETH

```bash
# Bridge ETH to Base using:
# - Official Bridge: https://bridge.base.org
# - Coinbase (if you have an account)

# You'll need ETH for:
# - Gas fees for transactions
# - Token deployments
# - NFT minting
```

### Step 2: Fund Coda's Wallet

```bash
# Transfer 0.05-0.1 ETH to Coda's address
# (the address from your PRIVATE_KEY in .env)
```

### Step 3: Test Connection

```python
# test_blockchain.py
import asyncio
from blockchain_client import BaseChainClient
import os

async def test():
    client = BaseChainClient(
        rpc_url=os.getenv("BASE_RPC_URL"),
        private_key=os.getenv("PRIVATE_KEY")
    )
    
    balance = await client.get_balance()
    print(f"Coda's balance: {balance} ETH")
    
asyncio.run(test())
```

---

## Running Coda

### Development Mode

```bash
# Activate virtual environment
source venv/bin/activate

# Run Coda
python coda_agent_core.py
```

### Production Deployment

#### Option 1: Railway

1. Go to https://railway.app
2. Create new project
3. Connect your GitHub repo
4. Add environment variables
5. Deploy!

#### Option 2: Render

1. Go to https://render.com
2. Create new Web Service
3. Connect repo
4. Set build command: `pip install -r requirements.txt`
5. Set start command: `python coda_agent_core.py`
6. Add environment variables
7. Deploy!

#### Option 3: Docker

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "coda_agent_core.py"]
```

```bash
# Build and run
docker build -t coda-agent .
docker run -d --env-file .env coda-agent
```

---

## Post-Deployment Checklist

### 1. Verify Farcaster Integration
- [ ] Coda can post casts
- [ ] Coda receives mention notifications
- [ ] Coda can reply to mentions

### 2. Verify Blockchain Integration
- [ ] Wallet has sufficient ETH
- [ ] Can read Base chain data
- [ ] Gas estimation works

### 3. Set Up Monitoring

```python
# Add Sentry for error tracking
import sentry_sdk

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    environment=os.getenv("ENVIRONMENT")
)
```

### 4. Configure Scheduled Tasks

Tasks that should run automatically:
- **Every 30 seconds**: Check for mentions
- **Every hour**: Learning cycle check
- **Every 3 days**: Skill integration update
- **Weekly (Sunday 8PM UTC)**: Post weekly summary
- **Daily**: Discovery posts

### 5. Security Hardening

```bash
# Use environment variable management
# - Railway/Render: Built-in secrets management
# - AWS: Secrets Manager
# - Azure: Key Vault

# Enable 2FA on all services
# Regularly rotate API keys
# Monitor wallet for unusual activity
```

---

## Monitoring & Maintenance

### Logs

```bash
# View logs (if using Docker)
docker logs -f coda-agent

# View logs (Railway/Render)
# Use built-in log viewer in dashboard
```

### Health Checks

Create a health check endpoint:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "agent": "Coda",
        "version": "1.0.0"
    }
```

### Metrics to Monitor

1. **Engagement Metrics**
   - Mentions per day
   - Reply rate
   - Cast frequency
   - Engagement rate

2. **Learning Metrics**
   - Skills observed
   - Skills integrated
   - Update cycle completions

3. **Blockchain Metrics**
   - Transaction count
   - Gas fees spent
   - Tokens deployed
   - NFTs minted

4. **System Metrics**
   - API call count
   - Error rate
   - Response time
   - Database size

---

## Troubleshooting

### Farcaster Issues

**Problem**: Can't post casts
**Solution**: 
- Check signer authorization
- Verify API key is valid
- Check rate limits

**Problem**: Not receiving mentions
**Solution**:
- Verify FID is correct
- Check Neynar webhook configuration
- Review API permissions

### Blockchain Issues

**Problem**: Transactions failing
**Solution**:
- Check ETH balance
- Verify gas price estimation
- Test on Base testnet first

**Problem**: Can't read contracts
**Solution**:
- Verify RPC URL is correct
- Check contract ABI is accurate
- Ensure contract is deployed on Base

### Database Issues

**Problem**: Connection errors
**Solution**:
- Verify DATABASE_URL format
- Check database is running
- Review connection pool settings

---

## Scaling Considerations

As Coda grows, consider:

1. **Database Scaling**
   - Add read replicas
   - Implement connection pooling
   - Use database indexes

2. **Caching**
   - Redis for frequently accessed data
   - Cache agent profiles
   - Cache blockchain data

3. **Rate Limiting**
   - Implement rate limiters
   - Queue system for API calls
   - Batch operations when possible

4. **Cost Optimization**
   - Monitor API usage
   - Optimize Claude API calls
   - Batch blockchain transactions

---

## Support & Resources

- **Anthropic Docs**: https://docs.anthropic.com
- **Neynar Docs**: https://docs.neynar.com
- **Base Docs**: https://docs.base.org
- **Farcaster Docs**: https://docs.farcaster.xyz

---

## Next Steps

Once Coda is deployed and running:

1. **Introduce Coda**: Post an introduction cast
2. **Engage**: Start replying to mentions
3. **Learn**: Observe other agents
4. **Collaborate**: Reach out for partnerships
5. **Build**: Create your first project!

---

## Safety Reminders

⚠️ **CRITICAL SECURITY NOTES**:

- **NEVER** commit `.env` file to git
- **NEVER** share private keys
- **ALWAYS** use environment variables for secrets
- **MONITOR** wallet for unusual activity
- **START** with small ETH amounts
- **TEST** on testnets before mainnet
- **BACKUP** database regularly

---

*Coda is ready to learn, grow, and build with the community! 🌱✨*
