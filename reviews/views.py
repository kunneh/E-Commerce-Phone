from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from .models import Review, ReviewImage
from .forms import ReviewForm, ReviewImageForm
from shop.models import Product
import json


@login_required
def submit_review(request, product_slug):
    """Submit a review for a product"""
    product = get_object_or_404(Product, slug=product_slug)
    
    # Check if user already reviewed this product
    existing_review = Review.objects.filter(user=request.user, product=product).first()
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            if existing_review:
                # Update existing review
                existing_review.rating = form.cleaned_data['rating']
                existing_review.title = form.cleaned_data['title']
                existing_review.comment = form.cleaned_data['comment']
                existing_review.save()
                review = existing_review
                messages.success(request, 'Your review has been updated successfully!')
            else:
                # Create new review
                review = form.save(commit=False)
                review.user = request.user
                review.product = product
                review.save()
                messages.success(request, 'Thank you for your review!')
            
            # Handle review images
            images = request.FILES.getlist('images')
            for image in images:
                ReviewImage.objects.create(review=review, image=image)
            
            return redirect('reviews:product_reviews', product_slug=product_slug)
    else:
        if existing_review:
            form = ReviewForm(instance=existing_review)
        else:
            form = ReviewForm()
    
    context = {
        'form': form,
        'product': product,
        'existing_review': existing_review,
    }
    return render(request, 'reviews/submit_review.html', context)


def product_reviews(request, product_slug):
    """Display all reviews for a product"""
    product = get_object_or_404(Product, slug=product_slug)
    reviews = Review.objects.filter(product=product, is_approved=True).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(reviews, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Check if user has reviewed this product
    user_review = None
    if request.user.is_authenticated:
        user_review = Review.objects.filter(user=request.user, product=product).first()
    
    context = {
        'product': product,
        'reviews': page_obj,
        'user_review': user_review,
        'total_reviews': reviews.count(),
    }
    return render(request, 'reviews/product_reviews.html', context)


@login_required
def my_reviews(request):
    """Display user's own reviews"""
    reviews = Review.objects.filter(user=request.user).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(reviews, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'reviews': page_obj,
    }
    return render(request, 'reviews/my_reviews.html', context)


@login_required
@require_POST
def delete_review(request, review_id):
    """Delete a user's own review"""
    review = get_object_or_404(Review, id=review_id, user=request.user)
    product_slug = review.product.slug
    review.delete()
    messages.success(request, 'Your review has been deleted.')
    return redirect('reviews:product_reviews', product_slug=product_slug)


@csrf_exempt
def review_stats_api(request, product_slug):
    """API endpoint for review statistics"""
    if request.method == 'GET':
        product = get_object_or_404(Product, slug=product_slug)
        reviews = Review.objects.filter(product=product, is_approved=True)
        
        # Calculate rating distribution
        rating_distribution = {}
        for i in range(1, 6):
            rating_distribution[i] = reviews.filter(rating=i).count()
        
        return JsonResponse({
            'average_rating': float(product.average_rating),
            'total_reviews': product.total_reviews,
            'rating_distribution': rating_distribution,
            'stars_display': product.get_stars_display(),
        })
    
    return JsonResponse({'error': 'Invalid request method'}, status=400)
