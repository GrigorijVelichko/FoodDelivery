from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from .models import Cart, CartItem, FoodItem, Restaurant


class RestaurantModelTest(TestCase):
    def test_string_representation(self):
        restaurant = Restaurant.objects.create(
            name='Cafe',
            address='Here 23',
            phone='+380000000000',
        )
        self.assertEqual(str(restaurant), 'Cafe')


class CartModelTest(TestCase):
    def test_cart_item_and_cart_total_price(self):
        user = User.objects.create_user(
            username='testuser',
            password='testpass123',
        )
        restaurant = Restaurant.objects.create(
            name='Cafe',
            address='Here 23',
            phone='+380000000000',
        )
        food_item = FoodItem.objects.create(
            restaurant=restaurant,
            name='Pizza',
            price=Decimal('150.00'),
        )
        cart = Cart.objects.create(user=user)
        cart_item = CartItem.objects.create(
            cart=cart,
            food_item=food_item,
            quantity=2,
        )

        expected_total = Decimal('300.00')
        self.assertEqual(cart_item.total_price, expected_total)
        self.assertEqual(cart.total_price, expected_total)
