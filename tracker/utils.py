import requests

SYMBOL_TO_COINGECKO_ID = {
    'BTC': 'bitcoin',
    'ETH': 'ethereum',
    'DOGE': 'dogecoin',
    'SOL': 'solana',
    'ADA': 'cardano',
    'AVAX': 'avalanche-2',
    'MATIC': 'matic-network',
    'XRP': 'ripple',
    'USDT': 'tether',
}

def get_crypto_price(symbol):
    coin_id = SYMBOL_TO_COINGECKO_ID.get(symbol.upper())
    if not coin_id:
        return 0
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies=usd"
    try:
        response = requests.get(url)
        data = response.json()
        return data.get(coin_id, {}).get('usd', 0)
    except Exception as e:
        print(f"Error getting price for {symbol}: {e}")
        return 0
