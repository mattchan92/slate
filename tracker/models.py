from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone  

class Entry(models.Model):
    TYPE_CHOICES = [
        ('asset', 'Asset'),
        ('debt', 'Debt'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    value = models.FloatField()
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (${self.value}) - {self.type}"

class NetWorthSnapshot(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    net_worth = models.FloatField()
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} - ${self.net_worth} on {self.timestamp.strftime('%Y-%m-%d')}"

class StockHolding(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    symbol = models.CharField(max_length=10)
    shares = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.symbol} ({self.shares} shares)"

class CryptoHolding(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    symbol = models.CharField(max_length=10)  # e.g., BTC, ETH
    amount = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.symbol} - {self.amount}"