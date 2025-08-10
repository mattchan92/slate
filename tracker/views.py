from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from .models import Entry, NetWorthSnapshot, StockHolding, CryptoHolding
from .forms import SignUpForm
import yfinance as yf
from .utils import get_crypto_price

def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('index')
    else:
        form = SignUpForm()
    return render(request, 'tracker/signup.html', {'form': form})

@login_required
def index(request):
    if request.method == "POST":
        form_type = request.POST.get('form_type')

        if form_type == "entry":
            name = request.POST['name']
            value = float(request.POST['value'])
            type = request.POST['type']
            Entry.objects.create(name=name, value=value, type=type, user=request.user)

        elif form_type == "stock": 
            symbol = request.POST['symbol'].upper()
            shares = float(request.POST['shares'])
            StockHolding.objects.create(user=request.user, symbol=symbol, shares=shares)
        elif form_type == "crypto":
            symbol = request.POST['symbol'].upper()
            amount = float(request.POST['amount'])
            CryptoHolding.objects.create(user=request.user, symbol=symbol, amount=amount)

        # Recalculate net worth and save snapshot
        assets = Entry.objects.filter(type='asset', user=request.user)
        debts = Entry.objects.filter(type='debt', user=request.user)
        total_assets = sum(a.value for a in assets)
        total_debts = sum(d.value for d in debts)

        stock_holdings = StockHolding.objects.filter(user=request.user)
        stock_total = 0
        for stock in stock_holdings:
            try:
                ticker = yf.Ticker(stock.symbol)
                live_price = ticker.history(period="1d")["Close"].iloc[-1]
                stock_total += round(live_price * stock.shares, 2)
            except Exception:
                pass  # you could optionally log an error or default to 0
        
        crypto_holdings = CryptoHolding.objects.filter(user=request.user)
        crypto_total = 0
        for crypto in crypto_holdings:
            price = get_crypto_price(crypto.symbol)
            crypto_total += round(price * crypto.amount, 2)

        net_worth = total_assets + stock_total + crypto_total - total_debts
        NetWorthSnapshot.objects.create(user=request.user, net_worth=net_worth)


        return redirect('index')

    # GET request — fetch everything for rendering
    assets = Entry.objects.filter(type='asset', user=request.user)
    debts = Entry.objects.filter(type='debt', user=request.user)
    total_assets = sum(a.value for a in assets)
    total_debts = sum(a.value for a in debts)
    snapshots = NetWorthSnapshot.objects.filter(user=request.user).order_by('-timestamp')
    stock_holdings = StockHolding.objects.filter(user=request.user)

    # Pull live prices from yfinance
    stock_total = 0  # Initialize total
    for stock in stock_holdings:
        try:
            ticker = yf.Ticker(stock.symbol)
            live_price = ticker.history(period="1d")["Close"].iloc[-1]
            stock.price = round(live_price, 2)
            stock.value = round(live_price * stock.shares, 2)
            stock_total += stock.value  # ✅ Add to total here
        except Exception:
            stock.price = None
            stock.value = None
    
    crypto_holdings = CryptoHolding.objects.filter(user=request.user)
    crypto_total = 0
    for crypto in crypto_holdings:
        price = get_crypto_price(crypto.symbol)
        crypto.price = round(price, 2)
        crypto.value = round(price * crypto.amount, 2)
        crypto_total += crypto.value

    net_worth = total_assets + stock_total + crypto_total - total_debts

    return render(request, 'tracker/index.html', {
        'assets': assets,
        'debts': debts,
        'net_worth': net_worth,
        'snapshots': snapshots,
        'stocks': stock_holdings,
        'cryptos': crypto_holdings,
    })
