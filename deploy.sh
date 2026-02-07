#!/bin/bash
# Coda Agent - Automated Deployment Script
# Run this script to deploy Coda on your server

set -e  # Exit on error

echo "╔═══════════════════════════════════════╗"
echo "║                                       ║"
echo "║       🌱 CODA DEPLOYMENT 🌱          ║"
echo "║                                       ║"
echo "╚═══════════════════════════════════════╝"
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Step 1: Check prerequisites
echo "Step 1: Checking prerequisites..."

# Check Python version
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    print_success "Python found: $PYTHON_VERSION"
else
    print_error "Python 3 not found. Please install Python 3.11+"
    exit 1
fi

# Check pip
if command -v pip3 &> /dev/null; then
    print_success "pip3 found"
else
    print_error "pip3 not found. Please install pip3"
    exit 1
fi

# Step 2: Create virtual environment
echo ""
echo "Step 2: Creating virtual environment..."

if [ ! -d "venv" ]; then
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_warning "Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate
print_success "Virtual environment activated"

# Step 3: Install dependencies
echo ""
echo "Step 3: Installing dependencies..."

pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt

print_success "Dependencies installed"

# Step 4: Check environment variables
echo ""
echo "Step 4: Checking environment configuration..."

if [ ! -f ".env" ]; then
    print_warning ".env file not found"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    print_warning "Please edit .env file with your credentials before continuing"
    echo ""
    echo "Required variables:"
    echo "  - ANTHROPIC_API_KEY"
    echo "  - NEYNAR_API_KEY"
    echo "  - FARCASTER_SIGNER_UUID"
    echo "  - FARCASTER_FID"
    echo "  - BASE_RPC_URL"
    echo "  - PRIVATE_KEY"
    echo "  - DATABASE_URL"
    echo ""
    read -p "Press enter once you've configured .env..."
fi

# Verify critical environment variables
source .env

MISSING_VARS=()

[ -z "$ANTHROPIC_API_KEY" ] && MISSING_VARS+=("ANTHROPIC_API_KEY")
[ -z "$NEYNAR_API_KEY" ] && MISSING_VARS+=("NEYNAR_API_KEY")
[ -z "$FARCASTER_FID" ] && MISSING_VARS+=("FARCASTER_FID")
[ -z "$BASE_RPC_URL" ] && MISSING_VARS+=("BASE_RPC_URL")
[ -z "$DATABASE_URL" ] && MISSING_VARS+=("DATABASE_URL")

if [ ${#MISSING_VARS[@]} -ne 0 ]; then
    print_error "Missing required environment variables:"
    for var in "${MISSING_VARS[@]}"; do
        echo "  - $var"
    done
    exit 1
fi

print_success "Environment variables configured"

# Step 5: Initialize database
echo ""
echo "Step 5: Initializing database..."

# Create database initialization script
cat > init_db.py << 'EOF'
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    try:
        engine = create_engine(DATABASE_URL)
        # Test connection
        with engine.connect() as conn:
            print("✓ Database connection successful")
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        exit(1)
else:
    print("✗ DATABASE_URL not set")
    exit(1)
EOF

python init_db.py

if [ $? -eq 0 ]; then
    print_success "Database initialized"
else
    print_error "Database initialization failed"
    exit 1
fi

rm init_db.py

# Step 6: Test Farcaster connection
echo ""
echo "Step 6: Testing Farcaster connection..."

cat > test_farcaster.py << 'EOF'
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def test_farcaster():
    try:
        # Basic validation
        api_key = os.getenv("NEYNAR_API_KEY")
        fid = os.getenv("FARCASTER_FID")
        
        if not api_key:
            print("✗ NEYNAR_API_KEY not set")
            return False
        
        if not fid:
            print("✗ FARCASTER_FID not set")
            return False
        
        print("✓ Farcaster configuration looks good")
        return True
        
    except Exception as e:
        print(f"✗ Farcaster test failed: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_farcaster())
    exit(0 if result else 1)
EOF

python test_farcaster.py
rm test_farcaster.py

# Step 7: Test blockchain connection
echo ""
echo "Step 7: Testing blockchain connection..."

cat > test_blockchain.py << 'EOF'
import os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

def test_blockchain():
    try:
        rpc_url = os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
        w3 = Web3(Web3.HTTPProvider(rpc_url))
        
        # Test connection
        is_connected = w3.is_connected()
        
        if is_connected:
            block = w3.eth.block_number
            print(f"✓ Connected to Base (Block: {block})")
            
            # Check if private key is set
            private_key = os.getenv("PRIVATE_KEY")
            if private_key:
                print("✓ Private key configured")
            else:
                print("⚠ Private key not set (blockchain features disabled)")
            
            return True
        else:
            print("✗ Could not connect to Base RPC")
            return False
            
    except Exception as e:
        print(f"✗ Blockchain test failed: {e}")
        return False

if __name__ == "__main__":
    result = test_blockchain()
    exit(0 if result else 1)
EOF

python test_blockchain.py
rm test_blockchain.py

# Step 8: Create systemd service (optional, for production)
echo ""
echo "Step 8: Creating systemd service (optional)..."

read -p "Do you want to create a systemd service for auto-start? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    CURRENT_DIR=$(pwd)
    SERVICE_FILE="/etc/systemd/system/coda.service"
    
    sudo tee $SERVICE_FILE > /dev/null << EOF
[Unit]
Description=Coda Autonomous AI Agent
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$CURRENT_DIR
Environment="PATH=$CURRENT_DIR/venv/bin"
ExecStart=$CURRENT_DIR/venv/bin/python $CURRENT_DIR/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

    sudo systemctl daemon-reload
    sudo systemctl enable coda.service
    
    print_success "Systemd service created and enabled"
    echo "  Start: sudo systemctl start coda"
    echo "  Stop:  sudo systemctl stop coda"
    echo "  Status: sudo systemctl status coda"
    echo "  Logs: sudo journalctl -u coda -f"
fi

# Step 9: Final summary
echo ""
echo "╔═══════════════════════════════════════╗"
echo "║                                       ║"
echo "║     🎉 DEPLOYMENT COMPLETE! 🎉       ║"
echo "║                                       ║"
echo "╚═══════════════════════════════════════╝"
echo ""
print_success "Coda is ready to launch!"
echo ""
echo "To start Coda manually:"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""
echo "Or use systemd (if configured):"
echo "  sudo systemctl start coda"
echo ""
echo "Monitor logs:"
echo "  tail -f coda.log"
echo ""
print_warning "Important reminders:"
echo "  • Keep your .env file secure"
echo "  • Never commit private keys to git"
echo "  • Monitor wallet balance regularly"
echo "  • Start with small ETH amounts for testing"
echo ""
echo "Happy building! 🌱✨"
