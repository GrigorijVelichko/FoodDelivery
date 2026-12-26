from django.contrib import admin
from . import models


@admin.register(models.Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


class FoodItemInline(admin.TabularInline):
    model = models.FoodItem
    extra = 1


@admin.register(models.Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'owner', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'address', 'phone')
    inlines = [FoodItemInline]


@admin.register(models.FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant', 'category', 'price', 'is_available')
    list_filter = ('is_available', 'category', 'restaurant')
    search_fields = ('name', 'description')


class CartItemInline(admin.TabularInline):
    model = models.CartItem
    extra = 0


@admin.register(models.Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at')
    inlines = [CartItemInline]


class OrderItemInline(admin.TabularInline):
    model = models.OrderItem
    extra = 0


@admin.register(models.Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'restaurant', 'status', 'total_price', 'created_at')
    list_filter = ('status', 'restaurant', 'created_at')
    search_fields = ('user__username', 'shipping_address', 'phone')
    inlines = [OrderItemInline]