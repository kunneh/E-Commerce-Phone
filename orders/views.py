from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView
from .models import Order, OrderItem
from .forms import CheckoutForm
from .utils import send_order_confirmation_email, send_admin_notification_email
from cart.cart import Cart
from shop.models import Product
from decimal import Decimal
import json
import stripe
from django.conf import settings


@login_required
def checkout(request):
    cart = Cart(request)
    
    # Check if cart is empty
    if not cart:
        messages.warning(request, 'Your cart is empty. Please add some products before checkout.')
        return redirect('cart:cart_detail')
    
    stripe.api_key = settings.STRIPE_SECRET_KEY
    payment_intent = None
    client_secret = None
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Calculate totals
            total_amount = cart.get_total_price()
            shipping_fee = Decimal('50.00')  # Fixed shipping fee in GHS
            tax_amount = total_amount * Decimal('0.125')  # 12.5% VAT
            grand_total = total_amount + shipping_fee + tax_amount
            
            # Create Stripe PaymentIntent (amount in pesewas, so multiply by 100)
            intent = stripe.PaymentIntent.create(
                amount=int(grand_total * 100),
                currency='ghs',
                metadata={'integration_check': 'accept_a_payment', 'user_id': request.user.id},
            )
            
            # Create order
            order = form.save(commit=False)
            order.user = request.user
            order.total_amount = total_amount
            order.shipping_fee = shipping_fee
            order.tax_amount = tax_amount
            order.grand_total = grand_total
            order.stripe_payment_intent = intent['id']
            order.save()
            
            # Create order items
            for item in cart:
                OrderItem.objects.create(
                    order=order,
                    product=item['product'],
                    quantity=item['quantity'],
                    price=item['price'],
                    total=item['total_price']
                )
            
            # Clear cart
            cart.clear()
            
            # Send confirmation email to customer
            email_sent = send_order_confirmation_email(order)
            
            # Send notification email to admin
            admin_email_sent = send_admin_notification_email(order)
            
            if email_sent:
                messages.success(request, f'Order placed successfully! Your order ID is: {order.order_id}. Check your email for payment instructions.')
            else:
                messages.warning(request, f'Order placed successfully! Your order ID is: {order.order_id}. Email delivery failed, please contact us.')
            
            return redirect('orders:order_confirmation', order_id=order.order_id)
    else:
        form = CheckoutForm()
        # Calculate totals for PaymentIntent
        total_amount = cart.get_total_price()
        shipping_fee = Decimal('50.00')
        tax_amount = total_amount * Decimal('0.125')
        grand_total = total_amount + shipping_fee + tax_amount
        # Create a PaymentIntent for the frontend
        intent = stripe.PaymentIntent.create(
            amount=int(grand_total * 100),
            currency='ghs',
            metadata={'integration_check': 'accept_a_payment', 'user_id': request.user.id},
        )
        client_secret = intent.client_secret
    
    context = {
        'form': form,
        'cart': cart,
        'total_amount': cart.get_total_price(),
        'shipping_fee': Decimal('50.00'),
        'tax_amount': cart.get_total_price() * Decimal('0.125'),
        'grand_total': cart.get_total_price() + Decimal('50.00') + (cart.get_total_price() * Decimal('0.125')),
        'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
        'client_secret': client_secret,
    }
    
    return render(request, 'orders/checkout.html', context)


def order_confirmation(request, order_id):
    order = get_object_or_404(Order, order_id=order_id)
    payment_status = None
    # Check Stripe payment status if PaymentIntent exists
    if order.stripe_payment_intent:
        stripe.api_key = settings.STRIPE_SECRET_KEY
        try:
            intent = stripe.PaymentIntent.retrieve(order.stripe_payment_intent)
            payment_status = intent.status
            if intent.status == 'succeeded' and not order.paid:
                order.paid = True
                order.payment_status = 'paid'
                order.save()
        except Exception:
            payment_status = 'unknown'
    return render(request, 'orders/order_confirmation.html', {'order': order, 'payment_status': payment_status})


def order_tracking(request):
    order_id = request.GET.get('order_id', '')
    order = None
    
    if order_id:
        try:
            order = Order.objects.get(order_id=order_id)
        except Order.DoesNotExist:
            messages.error(request, 'Order not found. Please check your order ID.')
    
    return render(request, 'orders/order_tracking.html', {
        'order': order,
        'order_id': order_id
    })


@csrf_exempt
def track_order_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            order_id = data.get('order_id')
            
            if order_id:
                try:
                    order = Order.objects.get(order_id=order_id)
                    return JsonResponse({
                        'success': True,
                        'order': {
                            'order_id': order.order_id,
                            'status': order.status,
                            'customer_name': order.customer_name,
                            'grand_total': str(order.grand_total),
                            'created_at': order.created_at.strftime('%B %d, %Y'),
                            'items': [
                                {
                                    'product_name': item.product.name,
                                    'quantity': item.quantity,
                                    'price': str(item.price),
                                    'total': str(item.total)
                                }
                                for item in order.items.all()
                            ]
                        }
                    })
                except Order.DoesNotExist:
                    return JsonResponse({
                        'success': False,
                        'error': 'Order not found'
                    })
            else:
                return JsonResponse({
                    'success': False,
                    'error': 'Order ID is required'
                })
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Invalid JSON data'
            })
    
    return JsonResponse({
        'success': False,
        'error': 'Invalid request method'
    })


@login_required
def user_profile(request):
    """User profile page showing order history"""
    user_orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    return render(request, 'orders/user_profile.html', {
        'user_orders': user_orders,
        'user': request.user,
    })


@login_required
def user_order_detail(request, order_id):
    """User's specific order detail"""
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    return render(request, 'orders/user_order_detail.html', {'order': order}) 