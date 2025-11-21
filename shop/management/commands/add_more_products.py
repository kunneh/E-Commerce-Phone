from django.core.management.base import BaseCommand
from django.core.files import File
import tempfile
import requests
from shop.models import Category, Product, ProductImage
import os


class Command(BaseCommand):
    help = 'Add more products with various RAM and storage configurations'

    def handle(self, *args, **options):
        self.stdout.write('Adding more products with detailed specifications...')

        # Get existing categories
        categories = {}
        for category in Category.objects.all():
            categories[category.name] = category

        # Additional products with various specifications
        additional_products = [
            # High-end laptops with different RAM configurations
            {
                'name': 'MacBook Pro 14-inch M3 Max',
                'category': 'Laptops',
                'description': 'Ultimate MacBook Pro with M3 Max chip. Perfect for video editing, 3D rendering, and development.',
                'price': 35000.00,
                'old_price': 38000.00,
                'stock': 3,
                'condition': 'new',
                'brand': 'Apple',
                'model': 'MacBook Pro 14" M3 Max',
                'warranty': '1 Year Apple Warranty',
                'featured': True,
                'ram': '32GB',
                'storage': '2TB SSD',
                'camera': '1080p FaceTime HD Camera',
                'battery': 'Up to 22 hours',
                'image_url': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400&h=300&fit=crop'
            },
            {
                'name': 'ASUS ROG Strix G16',
                'category': 'Laptops',
                'description': 'Gaming laptop with RTX 4070, perfect for gaming and content creation.',
                'price': 22000.00,
                'old_price': 25000.00,
                'stock': 4,
                'condition': 'new',
                'brand': 'ASUS',
                'model': 'ROG Strix G16',
                'warranty': '2 Years ASUS Warranty',
                'featured': False,
                'ram': '16GB DDR5',
                'storage': '1TB NVMe SSD',
                'camera': '720p HD Camera',
                'battery': '90Whr',
                'image_url': 'https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=400&h=300&fit=crop'
            },
            {
                'name': 'Lenovo ThinkPad X1 Carbon',
                'category': 'Laptops',
                'description': 'Premium business laptop with Intel i7 processor and lightweight design.',
                'price': 16000.00,
                'old_price': 18000.00,
                'stock': 5,
                'condition': 'new',
                'brand': 'Lenovo',
                'model': 'ThinkPad X1 Carbon',
                'warranty': '3 Years Lenovo Warranty',
                'featured': False,
                'ram': '16GB LPDDR5',
                'storage': '512GB SSD',
                'camera': '1080p HD Camera',
                'battery': '57Whr',
                'image_url': 'https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=400&h=300&fit=crop'
            },

            # Smartphones with different RAM configurations
            {
                'name': 'OnePlus 12',
                'category': 'Smartphones',
                'description': 'Flagship killer with Snapdragon 8 Gen 3 and Hasselblad camera system.',
                'price': 6500.00,
                'old_price': 7000.00,
                'stock': 8,
                'condition': 'new',
                'brand': 'OnePlus',
                'model': 'OnePlus 12',
                'warranty': '2 Years OnePlus Warranty',
                'featured': True,
                'ram': '16GB LPDDR5X',
                'storage': '512GB UFS 4.0',
                'camera': '50MP Main + 48MP Ultra Wide + 64MP Telephoto',
                'battery': '5400mAh',
                'image_url': 'https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=400&h=300&fit=crop'
            },
            {
                'name': 'Google Pixel 8 Pro',
                'category': 'Smartphones',
                'description': 'Google\'s flagship with advanced AI features and exceptional camera performance.',
                'price': 7200.00,
                'old_price': 7800.00,
                'stock': 6,
                'condition': 'new',
                'brand': 'Google',
                'model': 'Pixel 8 Pro',
                'warranty': '2 Years Google Warranty',
                'featured': False,
                'ram': '12GB LPDDR5X',
                'storage': '256GB UFS 3.1',
                'camera': '50MP Main + 48MP Ultra Wide + 48MP Telephoto',
                'battery': '4950mAh',
                'image_url': 'https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=400&h=300&fit=crop'
            },
            {
                'name': 'Xiaomi 14 Ultra',
                'category': 'Smartphones',
                'description': 'Photography-focused smartphone with Leica optics and advanced camera system.',
                'price': 6800.00,
                'old_price': 7500.00,
                'stock': 7,
                'condition': 'new',
                'brand': 'Xiaomi',
                'model': '14 Ultra',
                'warranty': '2 Years Xiaomi Warranty',
                'featured': False,
                'ram': '16GB LPDDR5X',
                'storage': '1TB UFS 4.0',
                'camera': '50MP Main + 50MP Ultra Wide + 50MP Telephoto + 50MP Telephoto',
                'battery': '5000mAh',
                'image_url': 'https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=400&h=300&fit=crop'
            },

            # Used products with various specifications
            {
                'name': 'MacBook Pro 13-inch M1',
                'category': 'Laptops',
                'description': 'Used MacBook Pro with M1 chip. Excellent condition, perfect for students and professionals.',
                'price': 12000.00,
                'old_price': 15000.00,
                'stock': 2,
                'condition': 'used',
                'brand': 'Apple',
                'model': 'MacBook Pro 13" M1',
                'warranty': '6 Months Warranty',
                'featured': False,
                'ram': '8GB',
                'storage': '256GB SSD',
                'camera': '720p FaceTime HD Camera',
                'battery': 'Up to 20 hours',
                'image_url': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400&h=300&fit=crop'
            },
            {
                'name': 'iPhone 13 Pro',
                'category': 'Smartphones',
                'description': 'Used iPhone 13 Pro in excellent condition. A15 Bionic chip with Pro camera system.',
                'price': 4800.00,
                'old_price': 6000.00,
                'stock': 4,
                'condition': 'used',
                'brand': 'Apple',
                'model': 'iPhone 13 Pro',
                'warranty': '6 Months Warranty',
                'featured': False,
                'ram': '6GB',
                'storage': '128GB',
                'camera': '12MP Main + 12MP Ultra Wide + 12MP Telephoto',
                'battery': '3095mAh',
                'image_url': 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=400&h=300&fit=crop'
            },
            {
                'name': 'Samsung Galaxy Z Fold 5',
                'category': 'Smartphones',
                'description': 'Used foldable phone in good condition. Unique foldable display experience.',
                'price': 9500.00,
                'old_price': 12000.00,
                'stock': 1,
                'condition': 'used',
                'brand': 'Samsung',
                'model': 'Galaxy Z Fold 5',
                'warranty': '6 Months Warranty',
                'featured': True,
                'ram': '12GB',
                'storage': '512GB',
                'camera': '50MP Main + 12MP Ultra Wide + 10MP Telephoto',
                'battery': '4400mAh',
                'image_url': 'https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=400&h=300&fit=crop'
            },

            # Accessories and gadgets
            {
                'name': 'Apple Watch Series 9',
                'category': 'Gadgets',
                'description': 'Latest Apple Watch with advanced health monitoring and fitness tracking.',
                'price': 2800.00,
                'old_price': 3200.00,
                'stock': 10,
                'condition': 'new',
                'brand': 'Apple',
                'model': 'Apple Watch Series 9',
                'warranty': '1 Year Apple Warranty',
                'featured': False,
                'ram': '1GB',
                'storage': '32GB',
                'camera': 'N/A',
                'battery': 'Up to 18 hours',
                'image_url': 'https://images.unsplash.com/photo-1544117519-31a4b719223d?w=400&h=300&fit=crop'
            },
            {
                'name': 'DJI Mini 3 Pro Drone',
                'category': 'Gadgets',
                'description': 'Compact drone with 4K camera and advanced flight modes. Perfect for aerial photography.',
                'price': 3500.00,
                'old_price': 4000.00,
                'stock': 6,
                'condition': 'new',
                'brand': 'DJI',
                'model': 'Mini 3 Pro',
                'warranty': '1 Year DJI Warranty',
                'featured': False,
                'ram': 'N/A',
                'storage': 'MicroSD up to 256GB',
                'camera': '4K/60fps, 48MP Photos',
                'battery': '34 minutes flight time',
                'image_url': 'https://images.unsplash.com/photo-1507582020474-9a35b7d455d9?w=400&h=300&fit=crop'
            },
            {
                'name': 'GoPro Hero 11 Black',
                'category': 'Gadgets',
                'description': 'Action camera with 5.3K video and advanced stabilization. Perfect for sports and adventures.',
                'price': 1800.00,
                'old_price': 2200.00,
                'stock': 8,
                'condition': 'new',
                'brand': 'GoPro',
                'model': 'Hero 11 Black',
                'warranty': '1 Year GoPro Warranty',
                'featured': False,
                'ram': 'N/A',
                'storage': 'MicroSD up to 512GB',
                'camera': '5.3K/60fps, 27MP Photos',
                'battery': 'Up to 2 hours',
                'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=300&fit=crop'
            }
        ]

        for product_data in additional_products:
            category = categories[product_data['category']]
            
            product, created = Product.objects.get_or_create(
                name=product_data['name'],
                defaults={
                    'category': category,
                    'description': product_data['description'],
                    'price': product_data['price'],
                    'old_price': product_data['old_price'],
                    'stock': product_data['stock'],
                    'condition': product_data['condition'],
                    'brand': product_data['brand'],
                    'model': product_data['model'],
                    'warranty': product_data['warranty'],
                    'featured': product_data['featured'],
                    'ram': product_data['ram'],
                    'storage': product_data['storage'],
                    'camera': product_data['camera'],
                    'battery': product_data['battery'],
                }
            )
            
            if created:
                self.stdout.write(f'Created product: {product.name}')
                
                # Add product image
                try:
                    response = requests.get(product_data['image_url'])
                    if response.status_code == 200:
                        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as img_temp:
                            img_temp.write(response.content)
                            img_temp.flush()
                            temp_name = img_temp.name
                        product_image = ProductImage.objects.create(
                            product=product,
                            alt_text=f"{product.name} image",
                            is_main=True
                        )
                        with open(temp_name, 'rb') as img_file:
                            product_image.image.save(f"{product.slug}.jpg", File(img_file), save=True)
                        os.remove(temp_name)
                        self.stdout.write(f'Added image for: {product.name}')
                except Exception as e:
                    self.stdout.write(f'Could not add image for {product.name}: {e}')

        self.stdout.write(self.style.SUCCESS('Additional products created successfully!')) 