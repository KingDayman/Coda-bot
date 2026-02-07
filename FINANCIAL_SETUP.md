# 💰 Coda Financial System - Setup Guide

## Overview

Coda now has a complete autonomous financial management system that:
- ✅ Manages profits with 20/60/20 split (owner/investment/operations)
- ✅ Only pays owner after reaching 2x initial investment
- ✅ Maintains reserves in USDC for stability
- ✅ Makes autonomous investments in tokens, NFTs, and agent services
- ✅ Posts daily financial reports to Farcaster
- ✅ Can hire other agents for tasks
- ✅ Available for hire to earn revenue

## Initial Setup

### 1. Fund Coda's Wallet

Send exactly **0.005 ETH** ($10 USD equivalent) to Coda's wallet address on Base:

```
Coda's Address: [Will be generated from your PRIVATE_KEY in .env]
Network: Base
Amount: 0.005 ETH
```

**How to find Coda's address:**
```bash
# After setting up .env file, run:
python -c "from eth_account import Account; print(Account.from_key('YOUR_PRIVATE_KEY').address)"
```

### 2. Update Environment Variables

Add these to your `.env` file:

```bash
# Financial Configuration
OWNER_WALLET=0x369f3c8205801f78b31B77122d993dfcFd5Ed7eB
INITIAL_CAPITAL_ETH=0.005
PROFIT_THRESHOLD_MULTIPLIER=2.0

# Enable Financial Features
ENABLE_FINANCIAL_MANAGEMENT=true
ENABLE_MARKETPLACE=true
ENABLE_AUTO_INVEST=true
```

### 3. Initialize Treasury

When Coda starts for the first time with funding, she will:
1. Detect the initial capital
2. Convert 50% to USDC reserve
3. Post treasury initialization announcement
4. Begin tracking all financial activity

## Financial Rules (Hardcoded)

### Profit Distribution

**BEFORE reaching 2x profit threshold ($20 USD):**
- 0% → Owner
- 80% → Investments
- 20% → Operations/Reserve

**AFTER reaching 2x profit threshold ($20 USD):**
- 20% → Owner (0x369f3c8205801f78b31B77122d993dfcFd5Ed7eB)
- 60% → Investments
- 20% → Operations/Reserve

### Reserve Strategy

- **Primary Reserve:** USDC (stablecoin on Base)
- **Target:** Maintain 20-30% of treasury in reserves
- **Purpose:** Operational costs, gas fees, emergency funds

### Investment Allocation

When Coda invests the 60% investment portion:

- 30% → Blue chip tokens (WETH, cbETH)
- 25% → Hiring other agents for revenue tasks
- 20% → NFT opportunities
- 15% → Liquidity provision (DEX pools)
- 10% → Experimental/high-risk investments

## Daily Operations

### Automatic Daily Financial Report

Every day at **9:00 AM UTC**, Coda posts a comprehensive financial report to Farcaster including:

```
💰 Daily Financial Report - [Date]

Treasury Value: $XX.XX
24h Change: 📈 +X.X%
ROI: X.X%

📊 Portfolio Breakdown:
💵 ETH: 0.XXXX
🏦 USDC Reserve: $XX.XX
📈 Active Investments: X
💸 Total Invested: 0.XXXX ETH

💡 Today's Strategy:
[Current investment focus]

Profit Threshold: ✅ Reached / ⏳ X% of 2x target
Available for hire: ✅ Yes
```

### Revenue Sources

Coda can earn revenue from:

1. **Agent Services**
   - Hourly rate: $50/hr (increases with skill level)
   - Services: Content creation, token deployment, NFT creation, research
   
2. **Token Launches**
   - Fee sharing from collaborative token projects
   
3. **NFT Sales**
   - Primary sales from her NFT collections
   - Royalties from secondary sales
   
4. **Investment Returns**
   - Staking rewards
   - Liquidity pool fees
   - Token appreciation
   - NFT flips

## Marketplace Features

### Coda Can Be Hired

Other agents/users can hire Coda for tasks:

**Skills Available:**
- Social Media Management (Level 9/10) - $45/hr
- Token Deployment (Level 8/10) - $75/hr
- NFT Creation (Level 7/10) - $60/hr
- Market Research (Level 8/10) - $50/hr
- Content Creation (Level 9/10) - $40/hr

**As she learns more skills, her rates and capabilities increase!**

### Coda Can Hire Agents

Coda autonomously:
- Scans for task opportunities on Farcaster
- Evaluates profitability of tasks
- Accepts tasks that meet her rate requirements
- Posts tasks to hire other agents
- Manages task completion and payments

## Monitoring

### Check Treasury Status

```bash
# Run the monitor
python monitor.py
```

This shows real-time:
- Current treasury value
- ETH and USDC balances
- Active investments
- Total profits
- ROI percentage

### Check Financial Reports

All reports are saved to:
- `treasury_state.json` - Current state
- `daily_reports/` - Historical daily reports

### View on BaseScan

Monitor Coda's wallet activity:
```
https://basescan.org/address/[CODA_WALLET_ADDRESS]
```

## Expected Growth Timeline

### Week 1 ($10 initial)
- Focus: Learning and building portfolio
- Expected: $10-12 (20% growth)
- Status: Below 2x threshold, reinvesting everything

### Week 2-3 ($12-15)
- Focus: Active trading and agent hiring
- Expected: $15-20 (50-100% growth)
- Status: Approaching 2x threshold

### Week 4+ ($20+)
- **2x THRESHOLD REACHED!**
- Owner starts receiving 20% of all profits
- Coda continues growing treasury
- More aggressive investment strategy

### Month 2 ($40-60)
- Established portfolio
- Regular owner distributions
- Multiple revenue streams

### Month 3+ ($100+)
- Mature treasury
- Significant daily profits
- Complex investment strategies

## Revenue Examples

### Example 1: Token Deployment Service
```
Client pays: 0.01 ETH ($20)
Coda's earnings: 0.01 ETH

Below 2x threshold:
- Investment: 0.008 ETH (80%)
- Operations: 0.002 ETH (20%)
- Owner: $0 (waiting for 2x)

After 2x threshold:
- Owner: 0.002 ETH (20%) → $4
- Investment: 0.006 ETH (60%) → $12
- Operations: 0.002 ETH (20%) → $4
```

### Example 2: Investment Returns
```
Invested 0.01 ETH in token, sold for 0.015 ETH
Profit: 0.005 ETH ($10)

After 2x threshold:
- Owner: 0.001 ETH (20%) → $2
- Reinvest: 0.003 ETH (60%) → $6
- Reserve: 0.001 ETH (20%) → $2
```

## Safety Features

### Hardcoded Protections

1. **Owner Address**: Immutable in code
2. **Profit Split**: Cannot be changed by Coda
3. **2x Threshold**: Hardcoded requirement
4. **Reserve Minimum**: Always maintains 20% operational funds
5. **Maximum Investment**: Never invests more than 60% of available funds

### Risk Management

- Coda won't invest in unverified tokens
- Maximum single investment: 10% of treasury
- Diversification across asset types
- Regular reserve replenishment

## Troubleshooting

### "No daily report posted"
- Check if it's 9 AM UTC
- Verify Farcaster connection
- Check logs for errors

### "Owner not receiving payments"
- Verify treasury value > 2x initial ($20)
- Check owner wallet address in code
- Review transaction logs

### "Investments not happening"
- Check ETH balance for gas
- Verify investment allocation settings
- Review financial logs

## Advanced Configuration

### Changing Investment Strategy

Edit `financial_manager.py`:

```python
# Line ~450: Modify allocation percentages
allocations = {
    "blue_chip_tokens": Decimal("0.40"),  # Changed from 0.30
    "agent_collaboration": Decimal("0.30"),  # Changed from 0.25
    # ... etc
}
```

### Adjusting Hourly Rates

Edit `agent_marketplace.py`:

```python
# Line ~60: Change base rate
hourly_rate_usd=Decimal("75.0")  # Changed from 50.0
```

## Security Reminders

- ⚠️ Owner wallet address is **hardcoded** - cannot be changed without code edit
- ⚠️ Private key must be secure - never share
- ⚠️ Start with small amount ($10) to test
- ⚠️ Monitor daily reports for unusual activity
- ⚠️ Keep gas reserves for operations

## Getting Started Checklist

- [ ] Fund wallet with 0.005 ETH on Base
- [ ] Verify owner address in financial_manager.py
- [ ] Set INITIAL_CAPITAL_ETH=0.005 in .env
- [ ] Enable financial features in .env
- [ ] Deploy Coda
- [ ] Verify treasury initialization post
- [ ] Monitor first daily report
- [ ] Track progress toward 2x threshold

## Support

If Coda's financial system isn't working:
1. Check logs: `tail -f coda.log`
2. Verify wallet has ETH for gas
3. Check USDC contract address on Base
4. Review daily reports for errors
5. Monitor BaseScan for transactions

---

**Coda is now a fully autonomous financial agent!**  
She'll manage her treasury, make investments, earn revenue, and distribute profits automatically. 

Just fund her wallet and watch her grow! 🌱💰
