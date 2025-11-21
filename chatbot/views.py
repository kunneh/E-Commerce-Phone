from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Q
import json
import re
from .models import ChatSession, ChatMessage, FAQ
from shop.models import Product, Category


def chatbot_view(request):
    """Main chatbot interface"""
    # Get or create chat session
    session_id = request.session.get('chat_session_id')
    if session_id:
        try:
            session = ChatSession.objects.get(session_id=session_id, is_active=True)
        except ChatSession.DoesNotExist:
            session = None
    else:
        session = None
    
    if not session:
        session = ChatSession.objects.create(
            user=request.user if request.user.is_authenticated else None,
            customer_name=request.user.get_full_name() if request.user.is_authenticated else '',
            customer_email=request.user.email if request.user.is_authenticated else ''
        )
        request.session['chat_session_id'] = str(session.session_id)
        
        # Send welcome message
        welcome_message = ChatMessage.objects.create(
            session=session,
            message_type='bot',
            content="👋 Hello! I'm IC's Shop Assistant. How can I help you today?\n\nI can help you with:\n• Product information and recommendations\n• Order tracking and status\n• General questions about our services\n• Technical support\n\nJust type your question below!"
        )
    
    # Get recent messages
    messages = session.messages.all()[:50]
    
    # Get popular FAQs
    faqs = FAQ.objects.filter(is_active=True)[:5]
    
    context = {
        'session': session,
        'messages': messages,
        'faqs': faqs,
    }
    return render(request, 'chatbot/chatbot.html', context)


@csrf_exempt
def send_message(request):
    """Handle incoming chat messages"""
    if request.method == 'POST':
        data = json.loads(request.body)
        message_content = data.get('message', '').strip()
        session_id = data.get('session_id')
        
        if not message_content or not session_id:
            return JsonResponse({'error': 'Invalid message or session'}, status=400)
        
        try:
            session = ChatSession.objects.get(session_id=session_id, is_active=True)
        except ChatSession.DoesNotExist:
            return JsonResponse({'error': 'Session not found'}, status=404)
        
        # Save user message
        user_message = ChatMessage.objects.create(
            session=session,
            message_type='user',
            content=message_content
        )
        
        # Generate bot response
        bot_response = generate_bot_response(message_content, session)
        
        # Save bot response
        bot_message = ChatMessage.objects.create(
            session=session,
            message_type='bot',
            content=bot_response
        )
        
        return JsonResponse({
            'user_message': {
                'id': user_message.id,
                'content': user_message.content,
                'timestamp': user_message.timestamp.isoformat()
            },
            'bot_response': {
                'id': bot_message.id,
                'content': bot_message.content,
                'timestamp': bot_message.timestamp.isoformat()
            }
        })
    
    return JsonResponse({'error': 'Invalid request method'}, status=405)


def generate_bot_response(message, session):
    """Generate intelligent bot response based on user message"""
    message_lower = message.lower()
    
    # Product-related queries
    if any(word in message_lower for word in ['product', 'item', 'phone', 'laptop', 'computer', 'tablet', 'watch']):
        return handle_product_query(message_lower)
    
    # Order-related queries
    elif any(word in message_lower for word in ['order', 'track', 'delivery', 'shipping', 'status']):
        return handle_order_query(message_lower, session)
    
    # Price-related queries
    elif any(word in message_lower for word in ['price', 'cost', 'expensive', 'cheap', 'discount', 'sale']):
        return handle_price_query(message_lower)
    
    # Contact/support queries
    elif any(word in message_lower for word in ['contact', 'support', 'help', 'phone', 'email', 'address']):
        return handle_contact_query()
    
    # FAQ matching
    faq_response = match_faq(message_lower)
    if faq_response:
        return faq_response
    
    # Default response
    return get_default_response()


def handle_product_query(message):
    """Handle product-related queries"""
    # Extract product keywords
    product_keywords = []
    if 'iphone' in message or 'phone' in message:
        product_keywords.append('phone')
    if 'laptop' in message or 'computer' in message:
        product_keywords.append('laptop')
    if 'tablet' in message or 'ipad' in message:
        product_keywords.append('tablet')
    if 'watch' in message:
        product_keywords.append('watch')
    
    if product_keywords:
        # Get relevant products
        products = Product.objects.filter(
            Q(name__icontains=product_keywords[0]) | 
            Q(category__name__icontains=product_keywords[0]),
            available=True
        )[:3]
        
        if products:
            response = f"Here are some {product_keywords[0]} products I found:\n\n"
            for product in products:
                response += f"📱 **{product.name}**\n"
                response += f"💰 Price: GHS {product.price:,.2f}\n"
                response += f"⭐ Rating: {product.get_stars_display()}\n"
                response += f"🔗 View: /product/{product.slug}/\n\n"
            response += "Would you like to know more about any specific product?"
        else:
            response = f"I couldn't find specific {product_keywords[0]} products. You can browse our full catalog at /gallery/ or tell me what you're looking for!"
    else:
        response = "I'd be happy to help you find products! What type of device are you looking for? (phones, laptops, tablets, etc.)"
    
    return response


def handle_order_query(message, session):
    """Handle order-related queries"""
    if 'track' in message or 'status' in message:
        if session.user:
            return "I can help you track your orders! Please visit your profile page at /orders/profile/ to see all your orders and their status. You can also use our order tracking tool at /orders/tracking/."
        else:
            return "To track your orders, you'll need to log in first. You can then visit your profile page or use our order tracking tool. Would you like me to help you with anything else?"
    
    elif 'delivery' in message or 'shipping' in message:
        return "We offer fast and reliable delivery across Ghana! Shipping typically takes 1-3 business days for major cities and 3-5 days for other areas. Delivery fees vary by location. Would you like to know more about our shipping options?"
    
    else:
        return "I can help you with order tracking, delivery information, and order status. What specific information do you need about your order?"


def handle_price_query(message):
    """Handle price-related queries"""
    if 'expensive' in message:
        return "We offer competitive prices on all our products! We also have regular sales and discounts. You can check our current deals in our gallery, and we offer financing options for larger purchases."
    
    elif 'discount' in message or 'sale' in message:
        return "We regularly offer discounts and special promotions! Check our gallery for current deals, and follow us for updates on sales and special offers."
    
    elif 'cheap' in message or 'affordable' in message:
        return "We have products at various price points to fit different budgets! From budget-friendly options to premium devices, we have something for everyone. What's your budget range?"
    
    else:
        return "Our prices are competitive and we offer various payment options including installment plans. Is there a specific product you're interested in? I can help you find the best value!"


def handle_contact_query():
    """Handle contact/support queries"""
    return """Here's how you can reach us:

📧 **Email**: support@icsshop.com
📞 **Phone**: +233 XX XXX XXXX
📍 **Address**: [Your Business Address]
🕒 **Hours**: Mon-Fri 9AM-6PM, Sat 10AM-4PM

You can also:
• Visit our Contact page: /contact/
• Use this chat for immediate assistance
• Check our FAQ section for common questions

What specific help do you need?"""


def match_faq(message):
    """Match user message with FAQ entries"""
    faqs = FAQ.objects.filter(is_active=True)
    
    for faq in faqs:
        # Simple keyword matching
        faq_words = set(faq.question.lower().split())
        message_words = set(message.split())
        
        if faq_words.intersection(message_words):
            return f"**Q: {faq.question}**\n\nA: {faq.answer}"
    
    return None


def get_default_response():
    """Default response when no specific handler matches"""
    responses = [
        "I'm here to help! Could you please be more specific about what you're looking for?",
        "I didn't quite understand that. Could you rephrase your question?",
        "I'm still learning! Could you try asking about our products, orders, or general support?",
        "Let me help you better. Are you looking for product information, order help, or something else?",
    ]
    
    import random
    return random.choice(responses)


@login_required
def chat_history(request):
    """View chat history for logged-in users"""
    sessions = ChatSession.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'chatbot/chat_history.html', {'sessions': sessions})


@login_required
def chat_detail(request, session_id):
    """View specific chat session details"""
    session = get_object_or_404(ChatSession, session_id=session_id, user=request.user)
    messages = session.messages.all()
    return render(request, 'chatbot/chat_detail.html', {
        'session': session,
        'messages': messages
    })
