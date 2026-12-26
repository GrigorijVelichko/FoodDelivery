from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.db import transaction as db_transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView, View
from . import forms, models

MAX_CART_ITEM_QUANTITY = 20


class CustomLoginView(LoginView):
    template_name = 'deliver/login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = 'deliver:login'


class RegisterView(CreateView):
    template_name = 'deliver/register.html'
    form_class = UserCreationForm

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect(reverse_lazy('deliver:restaurant_list'))


class RestaurantListView(ListView):
    model = models.Restaurant
    template_name = 'deliver/restaurant_list.html'
    context_object_name = 'restaurants'

    def get_queryset(self):
        return models.Restaurant.objects.filter(is_active=True)


class RestaurantCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = models.Restaurant
    form_class = forms.RestaurantForm
    template_name = 'deliver/restaurant_form.html'
    success_url = reverse_lazy('deliver:restaurant_list')
    permission_denied_message = 'Створювати ресторани може тільки адміністратор або staff-користувач.'

    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser

    def form_valid(self, form):
        form.instance.owner = self.request.user
        form.instance.is_active = True
        messages.success(self.request, 'Ресторан створено.')
        return super().form_valid(form)


class RestaurantUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = models.Restaurant
    form_class = forms.RestaurantForm
    template_name = 'deliver/restaurant_form.html'
    permission_denied_message = 'Редагувати ресторан може його власник або адміністратор.'

    def test_func(self):
        restaurant = self.get_object()
        return restaurant.owner == self.request.user or self.request.user.is_superuser

    def get_success_url(self):
        return reverse_lazy('deliver:restaurant_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Дані ресторану оновлено.')
        return super().form_valid(form)


class RestaurantDetailView(DetailView):
    model = models.Restaurant
    template_name = 'deliver/restaurant_detail.html'
    context_object_name = 'restaurant'

    def get_queryset(self):
        return models.Restaurant.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['food_items'] = self.object.menu_items.filter(is_available=True)
        context['is_owner'] = (
            self.request.user.is_authenticated
            and self.object.owner == self.request.user
        )
        return context


class FoodItemCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = models.FoodItem
    form_class = forms.FoodItemForm
    template_name = 'deliver/food_item_form.html'
    permission_denied_message = 'Додавати страви може тільки власник ресторану.'

    def get_restaurant(self):
        return get_object_or_404(models.Restaurant, pk=self.kwargs['restaurant_pk'])

    def test_func(self):
        restaurant = self.get_restaurant()
        return restaurant.owner == self.request.user or self.request.user.is_superuser

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['restaurant'] = self.get_restaurant()
        return context

    def form_valid(self, form):
        form.instance.restaurant = self.get_restaurant()
        messages.success(self.request, 'Страву додано до меню.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(
            'deliver:restaurant_detail', kwargs={'pk': self.kwargs['restaurant_pk']}
        )


class FoodItemUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = models.FoodItem
    form_class = forms.FoodItemForm
    template_name = 'deliver/food_item_form.html'
    permission_denied_message = 'Редагувати страву може тільки власник ресторану.'

    def test_func(self):
        food_item = self.get_object()
        return (
            food_item.restaurant.owner == self.request.user
            or self.request.user.is_superuser
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['restaurant'] = self.object.restaurant
        return context

    def form_valid(self, form):
        messages.success(self.request, 'Страву оновлено.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(
            'deliver:restaurant_detail',
            kwargs={'pk': self.object.restaurant.pk},
        )


class CartAddItemView(LoginRequiredMixin, View):
    def post(self, request, food_item_pk):
        food_item = get_object_or_404(
            models.FoodItem, pk=food_item_pk, is_available=True
        )
        cart, _ = models.Cart.objects.get_or_create(user=request.user)

        existing_item = cart.items.select_related('food_item__restaurant').first()
        if existing_item and existing_item.food_item.restaurant != food_item.restaurant:
            messages.error(
                request,
                'У кошику вже є страви з іншого ресторану. Очистіть кошик або оформіть поточне замовлення.',
            )
            return redirect('deliver:cart_detail')

        try:
            quantity = int(request.POST.get('quantity', 1))
        except (TypeError, ValueError):
            quantity = 1
        quantity = min(max(1, quantity), MAX_CART_ITEM_QUANTITY)

        cart_item, created = models.CartItem.objects.get_or_create(
            cart=cart,
            food_item=food_item,
            defaults={'quantity': quantity},
        )
        if not created:
            new_quantity = min(cart_item.quantity + quantity, MAX_CART_ITEM_QUANTITY)
            if new_quantity == cart_item.quantity and cart_item.quantity >= MAX_CART_ITEM_QUANTITY:
                messages.error(
                    request,
                    f'Максимальна кількість однієї страви - {MAX_CART_ITEM_QUANTITY}.',
                )
                return redirect('deliver:cart_detail')
            cart_item.quantity = new_quantity
            cart_item.save()

        messages.success(request, f'Додано: {food_item.name}')
        return redirect('deliver:cart_detail')


class CartUpdateItemView(LoginRequiredMixin, View):
    def post(self, request, item_pk):
        cart_item = get_object_or_404(
            models.CartItem, pk=item_pk, cart__user=request.user
        )
        action = request.POST.get('action')

        if action == 'remove':
            cart_item.delete()
        elif action == 'increment':
            if cart_item.quantity < MAX_CART_ITEM_QUANTITY:
                cart_item.quantity += 1
                cart_item.save()
            else:
                messages.error(
                    request,
                    f'Максимальна кількість однієї страви - {MAX_CART_ITEM_QUANTITY}.',
                )
        elif action == 'decrement':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
            else:
                cart_item.delete()

        return redirect('deliver:cart_detail')


class CartDetailView(LoginRequiredMixin, DetailView):
    model = models.Cart
    template_name = 'deliver/cart_detail.html'
    context_object_name = 'cart'

    def get_object(self, queryset=None):
        cart, _ = models.Cart.objects.get_or_create(user=self.request.user)
        return cart

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['items'] = self.object.items.select_related(
            'food_item', 'food_item__restaurant'
        )
        context['checkout_form'] = forms.CheckoutForm()
        return context


class OrderCreateView(LoginRequiredMixin, View):
    def post(self, request):
        cart = get_object_or_404(models.Cart, user=request.user)
        cart_items = list(
            cart.items.select_related('food_item', 'food_item__restaurant')
        )

        if not cart_items:
            messages.error(request, 'Кошик порожній.')
            return redirect('deliver:cart_detail')

        unavailable_items = [
            item for item in cart_items if not item.food_item.is_available
        ]
        if unavailable_items:
            messages.error(
                request,
                'Деякі страви з кошика вже недоступні. Оновіть кошик.',
            )
            return redirect('deliver:cart_detail')

        form = forms.CheckoutForm(request.POST)
        if not form.is_valid():
            messages.error(request, 'Заповніть адресу доставки та телефон.')
            return redirect('deliver:cart_detail')

        restaurant = cart_items[0].food_item.restaurant
        if any(item.food_item.restaurant != restaurant for item in cart_items):
            messages.error(
                request,
                'У замовленні можуть бути страви тільки з одного ресторану.',
            )
            return redirect('deliver:cart_detail')

        total_price = sum(
            (item.total_price for item in cart_items),
            Decimal('0.00'),
        )

        with db_transaction.atomic():
            order = models.Order.objects.create(
                user=request.user,
                restaurant=restaurant,
                shipping_address=form.cleaned_data['shipping_address'],
                phone=form.cleaned_data['phone'],
                total_price=total_price,
            )

            order_items = [
                models.OrderItem(
                    order=order,
                    food_item=item.food_item,
                    food_item_name=item.food_item.name,
                    price=item.food_item.price,
                    quantity=item.quantity,
                )
                for item in cart_items
            ]
            models.OrderItem.objects.bulk_create(order_items)
            cart.items.all().delete()

        messages.success(request, f'Замовлення #{order.id} успішно оформлено.')
        return redirect('deliver:order_list')


class OrderListView(LoginRequiredMixin, ListView):
    model = models.Order
    template_name = 'deliver/order_list.html'
    context_object_name = 'orders'

    def get_queryset(self):
        return (
            models.Order.objects.filter(user=self.request.user)
            .prefetch_related('items__food_item')
            .order_by('-created_at')
        )


class RestaurantOrderListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = models.Order
    template_name = 'deliver/restaurant_orders.html'
    context_object_name = 'orders'
    permission_denied_message = 'Переглядати замовлення може власник ресторану або адміністратор.'

    def get_restaurant(self):
        return get_object_or_404(models.Restaurant, pk=self.kwargs['restaurant_pk'])

    def test_func(self):
        restaurant = self.get_restaurant()
        return restaurant.owner == self.request.user or self.request.user.is_superuser

    def get_queryset(self):
        restaurant = self.get_restaurant()
        return (
            models.Order.objects.filter(restaurant=restaurant)
            .select_related('user')
            .prefetch_related('items__food_item')
            .order_by('-created_at')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['restaurant'] = self.get_restaurant()
        return context


class OrderStatusUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = models.Order
    form_class = forms.OrderStatusForm
    template_name = 'deliver/order_status_form.html'
    permission_denied_message = 'Змінювати статус може власник ресторану або адміністратор.'

    def test_func(self):
        order = self.get_object()
        is_owner = order.restaurant and order.restaurant.owner == self.request.user
        return is_owner or self.request.user.is_superuser

    def form_valid(self, form):
        messages.success(self.request, f'Статус замовлення #{self.object.id} оновлено.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(
            'deliver:restaurant_orders',
            kwargs={'restaurant_pk': self.object.restaurant.pk},
        )
