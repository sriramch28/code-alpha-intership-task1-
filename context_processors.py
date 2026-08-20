from .cart import Cart
from .models import Category

def cart_context(request):
    cart = Cart(request)
    categories = Category.objects.all()
    return {
        'cart': cart,
        'cart_count': len(cart),
        'nav_categories': categories,
    }
