import os
import requests
from solana.rpc.api import Client
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from dotenv import load_dotenv

load_dotenv()

ALCHEMY_RPC = os.getenv("ALCHEMY_RPC")
if not ALCHEMY_RPC:
    print("❌ ALCHEMY_RPC not set")
    exit(1)

client = Client(ALCHEMY_RPC)

print("✅ Arbitron test bot is running on devnet!")
print(f"📡 Connected to: {ALCHEMY_RPC}\n")

def get_raydium_price():
    try:
        response = requests.get("https://api.raydium.io/v2/main/price", timeout=5)
        if response.status_code == 200:
            data = response.json()
            sol_mint = "So11111111111111111111111111111111111111112"
            sol_price = data.get(sol_mint, 0)
            if sol_price and float(sol_price) > 0:
                return float(sol_price)
    except:
        pass
    return None

def get_coingecko_price():
    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=solana&vs_currencies=usd"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            return float(data["solana"]["usd"])
    except:
        pass
    return None

def simulate_flash_loan():
    """Simulate a flash loan from Solend on devnet"""
    print("\n💸 Simulating flash loan from Solend...")
    
    loan_amount = 1.0
    fee_rate = 0.003
    fee = loan_amount * fee_rate
    total_repay = loan_amount + fee
    
    print(f"   Loan amount: {loan_amount} SOL")
    print(f"   Fee (0.3%): {fee:.4f} SOL")
    print(f"   Total to repay: {total_repay:.4f} SOL")
    
    gross_profit = loan_amount * 0.005
    net_profit = gross_profit - fee
    
    print(f"   Gross profit (0.5% spread): {gross_profit:.4f} SOL")
    print(f"   Net profit after fee: {net_profit:.4f} SOL")
    
    if net_profit > 0:
        print(f"   ✅ Flash loan would be PROFITABLE: +{net_profit:.4f} SOL")
        return True
    else:
        print(f"   ❌ Flash loan would NOT be profitable")
        return False

try:
    blockhash_response = client.get_latest_blockhash()
    blockhash = blockhash_response.value.blockhash
    print(f"✅ Latest blockhash: {blockhash}\n")

    print("📊 Fetching SOL/USDC prices...\n")
    
    raydium_price = get_raydium_price()
    gecko_price = get_coingecko_price()
    
    if raydium_price:
        print(f"🔹 Raydium: ${raydium_price:.2f} per SOL")
    else:
        print("⚠️ Raydium price not available")
        
    if gecko_price:
        print(f"🔹 CoinGecko (market avg): ${gecko_price:.2f} per SOL")
    else:
        print("⚠️ CoinGecko price not available")
    
    if raydium_price and gecko_price:
        diff = abs(raydium_price - gecko_price)
        diff_pct = (diff / gecko_price) * 100
        
        print(f"\n📊 Price difference: ${diff:.2f} ({diff_pct:.2f}%)")
        
        if diff_pct > 0.5:
            print("✅ ARBITRAGE OPPORTUNITY DETECTED!")
            if raydium_price > gecko_price:
                print(f"   Buy on CoinGecko, sell on Raydium")
                simulate_flash_loan()
            else:
                print(f"   Buy on Raydium, sell on CoinGecko")
                simulate_flash_loan()
        else:
            print("⚠️ No significant arbitrage opportunity (need >0.5%)")
            simulate_flash_loan()
    else:
        print("\n⚠️ Not enough price data to compare.")
        simulate_flash_loan()

except Exception as e:
    print(f"❌ Error: {e}")