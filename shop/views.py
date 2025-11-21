from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.views.generic import ListView, DetailView
from django.contrib.auth.decorators import login_required
from .models import Product, Category, Contact, Wishlist
from .forms import ContactForm, ProductSearchForm
from django.db import models


def home(request):
    """Home page with featured products and categories"""
    slider_products = Product.objects.filter(show_in_slider=True, available=True)
    categories = Category.objects.all()
    stats = {
        'total_products': Product.objects.count(),
        'total_categories': Category.objects.count(),
    }
    return render(request, 'shop/home.html', {
        'slider_products': slider_products,
        'categories': categories,
        'stats': stats,
    })


class ProductListView(ListView):
    model = Product
    template_name = 'shop/product_list.html'
    context_object_name = 'products'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Product.objects.filter(available=True)
        
        # Search functionality
        query = self.request.GET.get('query')
        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) |
                Q(description__icontains=query) |
                Q(brand__icontains=query) |
                Q(model__icontains=query)
            )
        
        # Category filter
        category_slug = self.request.GET.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Price filter
        min_price = self.request.GET.get('min_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        
        max_price = self.request.GET.get('max_price')
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        # Condition filter
        condition = self.request.GET.get('condition')
        if condition:
            queryset = queryset.filter(condition=condition)
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['search_form'] = ProductSearchForm(self.request.GET)
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = 'shop/product_detail.html'
    context_object_name = 'product'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.get_object()
        context['related_products'] = Product.objects.filter(
            category=product.category,
            available=True
        ).exclude(id=product.id)[:4]
        return context


def category_list(request, category_slug):
    """Display products by category"""
    category = get_object_or_404(Category, slug=category_slug)
    products = Product.objects.filter(category=category, available=True)
    
    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'products': page_obj,
    }
    return render(request, 'shop/category_list.html', context)


def contact(request):
    """Contact form view"""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you for your message! We will get back to you soon.')
            return redirect('shop:contact')
    else:
        form = ContactForm()
    
    context = {
        'form': form,
    }
    return render(request, 'shop/contact.html', context)


def about(request):
    """About page"""
    return render(request, 'shop/about.html')


def gallery(request):
    """Gallery page showing all products, separated by condition"""
    fresh_products = Product.objects.filter(available=True, condition='new').order_by('-created_at')
    used_products = Product.objects.filter(available=True, condition='used').order_by('-created_at')

    # Pagination for each section
    fresh_paginator = Paginator(fresh_products, 16)
    used_paginator = Paginator(used_products, 16)
    fresh_page_number = request.GET.get('fresh_page')
    used_page_number = request.GET.get('used_page')
    fresh_page_obj = fresh_paginator.get_page(fresh_page_number)
    used_page_obj = used_paginator.get_page(used_page_number)

    context = {
        'fresh_products': fresh_page_obj,
        'used_products': used_page_obj,
        'categories': Category.objects.all(),
    }
    return render(request, 'shop/gallery.html', context)


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, available=True)
    # Related products (same category, not this product)
    related_products = Product.objects.filter(
        category=product.category,
        available=True
    ).exclude(id=product.id)[:4]
    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'shop/product_detail.html', context)


@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    wishlist.products.add(product)
    messages.success(request, f'Added {product.name} to your wishlist!')
    return redirect(request.META.get('HTTP_REFERER', 'shop:product_detail'), slug=product.slug)


@login_required
def remove_from_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist = Wishlist.objects.filter(user=request.user).first()
    if wishlist:
        wishlist.products.remove(product)
        messages.info(request, f'Removed {product.name} from your wishlist.')
    return redirect(request.META.get('HTTP_REFERER', 'shop:product_detail'), slug=product.slug)


@login_required
def wishlist_detail(request):
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    products = wishlist.products.all()
    return render(request, 'shop/wishlist.html', {'wishlist': wishlist, 'products': products}) 