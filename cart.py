from decimal import Decimal
from django.conf import settings
from .models import Product

class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('cart')
        if not cart:
            cart = self.session['cart'] = {}
        self.cart = cart
        self.coupon_code = self.session.get('coupon_code', '')
        self.discount_percent = self.session.get('discount_percent', 0)

    def apply_coupon(self, code):
        code = code.strip().upper()
        if code == 'AURA10':
            self.session['coupon_code'] = code
            self.session['discount_percent'] = 10
            self.coupon_code = code
            self.discount_percent = 10
            self.save()
            return True, "10% Discount applied with code AURA10!"
        elif code == 'AURA20':
            self.session['coupon_code'] = code
            self.session['discount_percent'] = 20
            self.coupon_code = code
            self.discount_percent = 20
            self.save()
            return True, "20% VIP Discount applied with code AURA20!"
        else:
            return False, "Invalid promo code."

    def remove_coupon(self):
        self.session['coupon_code'] = ''
        self.session['discount_percent'] = 0
        self.coupon_code = ''
        self.discount_percent = 0
        self.save()

    def add(self, product, quantity=1, override_quantity=False):
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {
                'quantity': 0,
                'price': str(product.price)
            }
        
        if override_quantity:
            self.cart[product_id]['quantity'] = int(quantity)
        else:
            self.cart[product_id]['quantity'] += int(quantity)
            
        if self.cart[product_id]['quantity'] <= 0:
            self.remove(product)
        else:
            self.save()

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        cart = self.cart.copy()

        for product in products:
            cart[str(product.id)]['product'] = product

        for item in cart.values():
            if 'product' in item:
                item['price'] = Decimal(item['price'])
                item['total_price'] = item['price'] * item['quantity']
                yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_subtotal_price(self):
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())

    def get_discount_amount(self):
        if self.discount_percent > 0:
            subtotal = self.get_subtotal_price()
            return round(subtotal * (Decimal(self.discount_percent) / Decimal(100)), 2)
        return Decimal('0.00')

    def get_tax(self):
        taxable_amount = self.get_subtotal_price() - self.get_discount_amount()
        return round(max(Decimal('0.00'), taxable_amount) * Decimal('0.08'), 2)

    def get_shipping(self):
        subtotal = self.get_subtotal_price()
        if subtotal == 0:
            return Decimal('0.00')
        elif subtotal > Decimal('100.00'):
            return Decimal('0.00') # Free shipping over $100
        return Decimal('15.00')

    def get_total_price(self):
        subtotal_after_discount = self.get_subtotal_price() - self.get_discount_amount()
        return max(Decimal('0.00'), subtotal_after_discount) + self.get_tax() + self.get_shipping()

    def clear(self):
        if 'cart' in self.session:
            del self.session['cart']
        self.remove_coupon()
        self.save()
