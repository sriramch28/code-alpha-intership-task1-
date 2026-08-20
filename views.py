from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q

from .models import Product, Category, Order, OrderItem, UserProfile
from .cart import Cart
from .forms import UserRegisterForm, CheckoutForm, UserProfileForm

def product_list(request):
    category_slug = request.GET.get('category')
    search_query = request.GET.get('q', '').strip()
    sort_by = request.GET.get('sort', 'newest')

    products = Product.objects.all()
    selected_category = None

    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=selected_category)

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    if sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    elif sort_by == 'rating':
        products = products.order_by('-rating')
    else:
        products = products.order_by('-created_at')

    featured_products = Product.objects.filter(is_featured=True)[:4]

    context = {
        'products': products,
        'selected_category': selected_category,
        'search_query': search_query,
        'sort_by': sort_by,
        'featured_products': featured_products,
    }
    return render(request, 'marketplace/product_list.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'marketplace/product_detail.html', context)


def cart_detail(request):
    cart = Cart(request)
    context = {
        'cart': cart,
    }
    return render(request, 'marketplace/cart.html', context)


@require_POST
def apply_coupon(request):
    cart = Cart(request)
    code = request.POST.get('coupon_code', '')
    success, message = cart.apply_coupon(code)
    if success:
        messages.success(request, message)
    else:
        messages.error(request, message)
    return redirect('cart_detail')


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    cart.add(product=product, quantity=quantity)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'cart_count': len(cart),
            'subtotal': str(cart.get_subtotal_price()),
            'message': f'"{product.name}" added to cart!'
        })

    messages.success(request, f'Added "{product.name}" to cart.')
    return redirect('cart_detail')


@require_POST
def cart_update(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    cart.add(product=product, quantity=quantity, override_quantity=True)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'cart_count': len(cart),
            'subtotal': str(cart.get_subtotal_price()),
            'tax': str(cart.get_tax()),
            'shipping': str(cart.get_shipping()),
            'total': str(cart.get_total_price()),
        })

    return redirect('cart_detail')


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'cart_count': len(cart),
            'subtotal': str(cart.get_subtotal_price()),
            'tax': str(cart.get_tax()),
            'shipping': str(cart.get_shipping()),
            'total': str(cart.get_total_price()),
            'message': f'"{product.name}" removed from cart.'
        })

    messages.info(request, f'Removed "{product.name}" from cart.')
    return redirect('cart_detail')


def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, 'Your cart is empty.')
        return redirect('product_list')

    initial_data = {}
    if request.user.is_authenticated:
        initial_data['email'] = request.user.email
        initial_data['full_name'] = request.user.get_full_name() or request.user.username
        if hasattr(request.user, 'profile'):
            profile = request.user.profile
            initial_data['phone'] = profile.phone
            initial_data['address'] = profile.address
            initial_data['city'] = profile.city
            initial_data['zip_code'] = profile.zip_code

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.total_amount = cart.get_total_price()
            order.save()

            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    product_name=item['product'].name,
                    price=item['price'],
                    quantity=item['quantity']
                )
                # Deduct stock
                item['product'].stock -= item['quantity']
                if item['product'].stock < 0:
                    item['product'].stock = 0
                item['product'].save()

            cart.clear()
            messages.success(request, 'Order placed successfully!')
            return redirect('order_success', order_id=order.id)
    else:
        form = CheckoutForm(initial=initial_data)

    context = {
        'cart': cart,
        'form': form,
    }
    return render(request, 'marketplace/checkout.html', context)


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    context = {
        'order': order,
    }
    return render(request, 'marketplace/order_success.html', context)


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user)
    context = {
        'orders': orders,
    }
    return render(request, 'marketplace/order_history.html', context)


def register_view(request):
    if request.user.is_authenticated:
        return redirect('product_list')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, f'Welcome to AuraMarket, {user.username}!')
            return redirect('product_list')
    else:
        form = UserRegisterForm()

    return render(request, 'marketplace/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('product_list')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', 'product_list')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()

    return render(request, 'marketplace/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('product_list')


@login_required
def profile_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        u_form = UserProfileForm(request.POST, instance=profile)
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        email = request.POST.get('email', '')

        if u_form.is_valid():
            u_form.save()
            request.user.first_name = first_name
            request.user.last_name = last_name
            if email:
                request.user.email = email
            request.user.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('profile')
    else:
        u_form = UserProfileForm(instance=profile, initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        })

    context = {
        'form': u_form,
        'user_obj': request.user,
    }
    return render(request, 'marketplace/profile.html', context)
