from django.urls import path
from . import views

app_name = 'deliver'

urlpatterns = [
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('register/', views.RegisterView.as_view(), name='register'),

    path('', views.RestaurantListView.as_view(), name='restaurant_list'),
    path('restaurant/<int:pk>/', views.RestaurantDetailView.as_view(), name='restaurant_detail'),
    path('restaurants/add/', views.RestaurantCreateView.as_view(), name='restaurant_create'),
    path('restaurant/<int:pk>/edit/', views.RestaurantUpdateView.as_view(), name='restaurant_update'),
    path('restaurant/<int:restaurant_pk>/menu/add/', views.FoodItemCreateView.as_view(), name='food_item_create'),
    path('menu/<int:pk>/edit/', views.FoodItemUpdateView.as_view(), name='food_item_update'),

    path('cart/', views.CartDetailView.as_view(), name='cart_detail'),
    path('cart/add/<int:food_item_pk>/', views.CartAddItemView.as_view(), name='cart_add_item'),
    path('cart/item/<int:item_pk>/update/', views.CartUpdateItemView.as_view(), name='cart_update_item'),

    path('orders/', views.OrderListView.as_view(), name='order_list'),
    path('orders/create/', views.OrderCreateView.as_view(), name='order_create'),
    path('orders/<int:pk>/status/', views.OrderStatusUpdateView.as_view(), name='order_status_update'),
    path('restaurant/<int:restaurant_pk>/orders/', views.RestaurantOrderListView.as_view(), name='restaurant_orders'),
]
