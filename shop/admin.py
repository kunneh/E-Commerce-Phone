from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, ProductImage, Contact


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image', 'alt_text', 'is_main']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'stock', 'available', 'featured', 'show_in_slider', 'created_at']
    list_filter = ['available', 'created_at', 'category', 'condition', 'featured']
    list_editable = ['price', 'stock', 'available', 'featured', 'show_in_slider']
    search_fields = ['name', 'description', 'brand', 'model']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline]
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'category', 'description')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'old_price', 'stock', 'available')
        }),
        ('Product Details', {
            'fields': ('condition', 'brand', 'model', 'warranty', 'featured', 'ram', 'storage', 'camera', 'battery')
        }),
        ('Promotion', {
            'fields': ('show_in_slider', 'promo_text')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'created_at', 'is_read']
    list_filter = ['is_read', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    readonly_fields = ['created_at']
    list_editable = ['is_read']
    
    def has_add_permission(self, request):
        return False  # Contacts can only be created through the contact form 