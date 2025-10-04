from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Products(models.Model):
    name = models.CharField(max_length=20)
    quantity = models.IntegerField(default=0)
    selling_price = models.DecimalField(default=0.0, decimal_places=2, max_digits=10)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
class Sales(models.Model):
    user = models.ForeignKey(User, related_name='usersales', on_delete=models.CASCADE)
    total_qty = models.IntegerField(default=0)
    total_price = models.DecimalField(default=0.0, decimal_places=2, max_digits=10)
    date_added = models.DateTimeField(auto_now_add=True)

class SalesItems(models.Model):
    sale = models.ForeignKey(Sales, related_name='salesitems', on_delete=models.CASCADE)
    product = models.ForeignKey(Products, on_delete=models.CASCADE)
    qty = models.IntegerField(default=0)
    price = models.DecimalField(default=0.0, decimal_places=2, max_digits=10)
    date_added = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('product', )





