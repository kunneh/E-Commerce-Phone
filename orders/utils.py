from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings


def send_order_confirmation_email(order):
    """
    Send order confirmation email to customer
    """
    subject = f'Order Confirmation - {order.order_id}'
    
    # Render HTML email template
    html_message = render_to_string('orders/emails/order_confirmation_email.html', {
        'order': order,
        'year': 2024,
    })
    
    # Create plain text version
    plain_message = strip_tags(html_message)
    
    # Send email
    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[order.customer_email],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def send_admin_notification_email(order):
    """
    Send notification email to admin about new order
    """
    subject = f'New Order Received - {order.order_id}'
    
    # Create simple admin notification
    message = f"""
    New order received:
    
    Order ID: {order.order_id}
    Customer: {order.customer_name}
    Email: {order.customer_email}
    Phone: {order.customer_phone}
    Total Amount: GHS {order.grand_total}
    Items: {order.items.count()}
    
    View order in admin: http://localhost:8000/admin/orders/order/{order.id}/
    """
    
    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.DEFAULT_FROM_EMAIL],  # Send to admin email
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending admin email: {e}")
        return False 