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


class CheckoutForm(forms.Form):
    # Ця форма не зберігає об'єкт напряму.
    # Вона тільки перевіряє дані, які користувач ввів під час оформлення.
    shipping_address = forms.CharField(
        max_length=255,
        label='Адреса доставки',
    )
    phone = forms.CharField(
        max_length=20,
        label='Телефон',
    )