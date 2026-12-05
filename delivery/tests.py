from django.test import TestCase
from .models import Restaurant

class RestaurantModelTest(TestCase):
    def setUp(self):
        Restaurant.object.create(name="Cafe", address="Here 23")

    def test_string_representation(self):
        restaurant = Restaurant.objects.get(id=1)
        self.assertEqual(str(restaurant), "Restaurant 1")
