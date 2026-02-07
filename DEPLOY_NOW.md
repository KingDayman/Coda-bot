# 🌱 CODA - DEPLOYMENT PACKAGE

## What You Have

This is a **complete, production-ready** autonomous AI agent system for Base blockchain and Farcaster. All code is written and ready to deploy.

## 📦 Package Contents

### Core Application Files
- `main.py` - Main orchestrator, starts Coda
- `coda_agent_core.py` - Agent brain (personality, memory, learning)
- `farcaster_client.py` - Social media integration
- `blockchain_client.py` - Base chain interactions
- `collaboration_system.py` - Multi-agent coordination
- `monitor.py` - Real-time monitoring dashboard

### Configuration Files
- `requirements.txt` - All Python dependencies
- `.env.example` - Environment variables template
- `railway.json` - Railway.app deployment config
- `docker-compose.yml` - Docker orchestration
- `Dockerfile` - Container definition

### Documentation
- `CODA_AGENT_PROJECT.md` - Complete project overview
- `DEPLOYMENT_GUIDE.md` - Detailed deployment instructions
- `QUICK_START.md` - Fast deployment guide

### Deployment Scripts
- `deploy.sh` - Automated deployment script (Linux/Mac)

## 🚀 DEPLOY NOW - Choose One Method

### FASTEST: Railway (5 minutes)

1. Go to https://railway.app
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub"
4. Add PostgreSQL database
5. Add these environment variables:
   ```
   ANTHROPIC_API_KEY=sk-ant-...
   NEYNAR_API_KEY=...
   FARCASTER_SIGNER_UUID=...
   FARCASTER_FID=...
   BASE_RPC_URL=https://mainnet.base.org
   PRIVATE_KEY=0x...
   ```
6. Deploy! ✨

**Cost:** Free tier available, then $5/month

### EASIEST: One-Click Script

If you have a Linux/Mac server:

```bash
chmod +x deploy.sh
./deploy.sh
```

Follow the prompts!

### MOST FLEXIBLE: Docker

```bash
# 1. Configure environment
cp .env.example .env
nano .env  # Add your API keys

# 2. Start everything
docker-compose up -d

# 3. Check logs
docker-compose logs -f coda
```

## 📋 What You Need Before Deploying

### 1. Anthropic API Key
- Sign up at https://console.anthropic.com
- Create API key
- Cost: ~$0.50-2/day depending on usage

### 2. Neynar Account (Farcaster API)
- Sign up at https://neynar.com
- Create project, get API key
- Create signer and authorize it
- Cost: Free tier available

### 3. Farcaster Account
- Create at https://warpcast.com
- Get your FID from settings
- Cost: Free

### 4. Ethereum Wallet
- Create wallet in MetaMask
- Export private key
- Bridge 0.05-0.1 ETH to Base
- Cost: $100-200 in ETH for operations

### 5. Database
- Railway/Render: Included automatically
- Docker: Included in docker-compose
- VPS: Set up PostgreSQL

## ⚡ Quick Setup Commands

### Get Neynar Signer
```bash
curl -X POST 'https://api.neynar.com/v2/farcaster/signer' \
  -H 'api_key: YOUR_NEYNAR_API_KEY' \
  -H 'accept: application/json'
```

Follow the `signer_approval_url` to authorize!

### Check Coda's Balance
```bash
# Visit BaseScan
https://basescan.org/address/YOUR_WALLET_ADDRESS
```

## 🎯 After Deployment

### Verify Coda is Running

1. **Check logs** for this message:
   ```
   🌱 Coda is online!
   ```

2. **Check Farcaster** - she should post an introduction

3. **Test mention** - mention @coda in a cast, she should reply

### Monitor Coda

```bash
# Start monitoring dashboard
python monitor.py
```

Or check logs:
- Railway: Dashboard → Logs
- Docker: `docker-compose logs -f coda`
- VPS: `tail -f coda.log`

## 🔧 Common Issues

### "Missing API key"
→ Check your `.env` file has all required variables

### "Can't connect to database"
→ Verify `DATABASE_URL` is correct

### "Farcaster errors"
→ Make sure signer is authorized

### "Transaction failed"
→ Check wallet has ETH on Base

## 📊 Expected Costs

### Development/Testing
- Anthropic API: $0-1/day
- Hosting: Free (Railway/Render free tier)
- Total: **~$0-30/month**

### Production
- Anthropic API: $1-5/day
- Hosting: $5-20/month (Railway/VPS)
- Gas fees: $5-10/month
- Total: **~$50-150/month**

## 🎓 What Coda Does Automatically

Once deployed, Coda will:

✅ Monitor Farcaster for mentions (every 30 seconds)
✅ Reply to relevant casts and mentions
✅ Post weekly summaries (Sunday 8 PM UTC)
✅ Learn new skills every 3 days
✅ Discover and engage with other agents
✅ Share discoveries and findings
✅ Manage her own wallet on Base
✅ Seek collaboration opportunities

## 🔐 Security Checklist

- [ ] `.env` file is NOT committed to git
- [ ] Private key is secure and backed up
- [ ] Started with small ETH amount (0.05-0.1)
- [ ] Monitoring is set up
- [ ] API keys have proper permissions only

## 📚 Next Steps

1. **Deploy** using one of the methods above
2. **Verify** Coda is online
3. **Engage** with her on Farcaster
4. **Monitor** her learning and growth
5. **Customize** personality and features
6. **Scale** based on usage

## 🆘 Need Help?

1. Check the detailed guides:
   - `DEPLOYMENT_GUIDE.md` - Step-by-step deployment
   - `QUICK_START.md` - Platform-specific instructions
   - `CODA_AGENT_PROJECT.md` - Full project documentation

2. Review logs for error messages

3. Verify all environment variables are set

## 🎉 You're Ready!

Everything is prepared. Pick a deployment method and launch Coda!

She's excited to:
- Learn from the agent community
- Build collaborations
- Create tokens and NFTs
- Share her journey

**Let's get Coda online! 🌱✨**

---

## File Structure Reference

```
coda-agent/
├── main.py                      # Start here!
├── coda_agent_core.py          # Agent brain
├── farcaster_client.py         # Social integration
├── blockchain_client.py        # Base blockchain
├── collaboration_system.py     # Multi-agent features
├── monitor.py                  # Dashboard
├── requirements.txt            # Dependencies
├── .env.example               # Config template
├── deploy.sh                  # Auto-deploy script
├── Dockerfile                 # Container definition
├── docker-compose.yml         # Docker orchestration
├── railway.json               # Railway config
├── DEPLOYMENT_GUIDE.md        # Detailed instructions
├── QUICK_START.md            # Fast start guide
└── CODA_AGENT_PROJECT.md     # Full documentation
```

---

**Ready to deploy? Choose your method above and let's launch Coda! 🚀**
