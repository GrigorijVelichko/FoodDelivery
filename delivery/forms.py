from django import forms
from . import models

class RestaurantForm(forms.ModelForm):
    class Meta:
        model = models.Restaurant
        fields = ['name', 'description', 'address', 'phone', 'image']

class FoodItemForm(forms.ModelForm):
    class Meta:
        model = models.FoodItem
        fields = ['category', 'name', 'description', 'price', 'image', 'is_available']

class CheckoutForm(forms.ModelForm):
    class Meta:
        shipping_address = forms.CharField(max_length=255, label='Shipping Address')
        phone = forms.CharField(max_length=20, label='Phone')