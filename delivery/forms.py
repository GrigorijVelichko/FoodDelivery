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

    def clean_price(self):
        price = self.cleaned_data['price']
        if price <= 0:
            raise forms.ValidationError('Ціна має бути більшою за 0.')
        return price


class CheckoutForm(forms.Form):
    # Ця форма не зберігає об'єкт напряму.
    # Вона тільки перевіряє дані, які користувач ввів під час оформлення.
    shipping_address = forms.CharField(
        max_length=255,
        label='Адреса доставки',
        widget=forms.TextInput(attrs={
            'placeholder': 'Наприклад: Харків, вул. Сумська, 1',
        }),
    )
    phone = forms.CharField(
        max_length=20,
        label='Телефон',
        widget=forms.TextInput(attrs={
            'placeholder': '+380...',
        }),
    )


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = models.Order
        fields = ['status']
