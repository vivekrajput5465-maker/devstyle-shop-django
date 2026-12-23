from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import CheckoutForm
from .models import Order, OrderItem, Product


def home(request):
    products = Product.objects.filter(active=True).order_by('pk')
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category in dict(Product.CATEGORIES):
        products = products.filter(category=category)
    return render(request, 'shop/home.html', {'products': products, 'query': query, 'category': category})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, active=True)
    return render(request, 'shop/product.html', {'product': product})


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Your account has been created.')
        return redirect('home')
    return render(request, 'shop/register.html', {'form': form})


def cart_data(request):
    saved = request.session.get('cart', {})
    products = Product.objects.filter(pk__in=saved.keys(), active=True)
    items = []
    total = Decimal('0.00')
    for product in products:
        quantity = saved[str(product.pk)]
        subtotal = product.price * quantity
        items.append({'product': product, 'quantity': quantity, 'subtotal': subtotal})
        total += subtotal
    return items, total


def cart(request):
    items, total = cart_data(request)
    return render(request, 'shop/cart.html', {'items': items, 'total': total})


@require_POST
def add_to_cart(request, pk):
    product = get_object_or_404(Product, pk=pk, active=True)
    saved = request.session.get('cart', {})
    key = str(pk)
    if saved.get(key, 0) >= product.stock:
        messages.error(request, 'There is not enough stock available.')
    else:
        saved[key] = saved.get(key, 0) + 1
        request.session['cart'] = saved
        messages.success(request, f'{product.name} added to your cart.')
    return redirect('cart')


@require_POST
def update_cart(request, pk):
    saved = request.session.get('cart', {})
    try:
        quantity = int(request.POST.get('quantity', '0'))
    except ValueError:
        messages.error(request, 'Enter a valid quantity.')
        return redirect('cart')
    key = str(pk)
    if quantity == 0:
        saved.pop(key, None)
    else:
        product = get_object_or_404(Product, pk=pk, active=True)
        if quantity < 0 or quantity > product.stock:
            messages.error(request, 'Quantity is outside the available stock.')
            return redirect('cart')
        saved[key] = quantity
    request.session['cart'] = saved
    return redirect('cart')


@login_required
def checkout(request):
    items, total = cart_data(request)
    if not items:
        messages.error(request, 'Your cart is empty.')
        return redirect('cart')
    form = CheckoutForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            with transaction.atomic():
                # Update only products with enough stock. Roll back if any fail.
                current_items = []
                current_total = Decimal('0.00')
                for item in items:
                    p = Product.objects.get(pk=item['product'].pk, active=True)
                    qty = item['quantity']
                    changed = Product.objects.filter(pk=p.pk, stock__gte=qty, active=True).update(stock=F('stock') - qty)
                    if not changed:
                        raise ValueError('Insufficient stock')
                    current_total += p.price * qty
                    current_items.append((p, qty))
                order = Order.objects.create(user=request.user, total=current_total, **form.cleaned_data)
                for product, quantity in current_items:
                    OrderItem.objects.create(order=order, product=product, product_name=product.name, price=product.price, quantity=quantity)
        except (ValueError, Product.DoesNotExist):
            messages.error(request, 'Availability changed. Please review your cart.')
            return redirect('cart')
        request.session['cart'] = {}
        messages.success(request, 'Demo order placed successfully!')
        return redirect('order_detail', pk=order.pk)
    return render(request, 'shop/checkout.html', {'form': form, 'items': items, 'total': total})


@login_required
def orders(request):
    records = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/orders.html', {'orders': records})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'shop/order_detail.html', {'order': order})
