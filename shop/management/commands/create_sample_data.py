from django.core.management.base import BaseCommand
from django.core.files import File
import tempfile
import requests
from shop.models import Category, Product, ProductImage
import os


class Command(BaseCommand):
    help = 'Create sample data for the shop'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create categories
        categories_data = [
            {
                'name': 'Smartphones',
                'description': 'Latest smartphones and mobile devices'
            },
            {
                'name': 'Laptops',
                'description': 'High-performance laptops and computers'
            },
            {
                'name': 'Accessories',
                'description': 'Phone and laptop accessories'
            },
            {
                'name': 'Gadgets',
                'description': 'Cool gadgets and electronics'
            }
        ]

        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description']}
            )
            categories[cat_data['name']] = category
            if created:
                self.stdout.write(f'Created category: {category.name}')

        # Sample products data with detailed specifications
        products_data = [
            # Fresh in Box Products
            {
                'name': 'iPhone 15 Pro Max',
                'category': 'Smartphones',
                'description': 'Latest iPhone with A17 Pro chip, 48MP camera, and titanium design. Features advanced photography capabilities and gaming performance.',
                'price': 8500.00,
                'old_price': 9000.00,
                'stock': 10,
                'condition': 'new',
                'brand': 'Apple',
                'model': 'iPhone 15 Pro Max',
                'warranty': '1 Year Apple Warranty',
                'featured': True,
                'ram': '8GB',
                'storage': '256GB',
                'camera': '48MP Main + 12MP Ultra Wide + 12MP Telephoto',
                'battery': '4441mAh',
                'image_url': 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=400&h=300&fit=crop'
            },
            {
                'name': 'Samsung Galaxy S24 Ultra',
                'category': 'Smartphones',
                'description': 'Premium Android flagship with S Pen and advanced AI features. Perfect for productivity and creativity.',
                'price': 7800.00,
                'old_price': 8200.00,
                'stock': 8,
                'condition': 'new',
                'brand': 'Samsung',
                'model': 'Galaxy S24 Ultra',
                'warranty': '2 Years Samsung Warranty',
                'featured': True,
                'ram': '12GB',
                'storage': '512GB',
                'camera': '200MP Main + 12MP Ultra Wide + 50MP Telephoto + 10MP Telephoto',
                'battery': '5000mAh',
                'image_url': 'https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=400&h=300&fit=crop'
            },
            {
                'name': 'MacBook Pro 16-inch',
                'category': 'Laptops',
                'description': 'Powerful laptop with M3 Pro chip, perfect for professionals, video editing, and development work.',
                'price': 25000.00,
                'old_price': 27000.00,
                'stock': 5,
                'condition': 'new',
                'brand': 'Apple',
                'model': 'MacBook Pro 16"',
                'warranty': '1 Year Apple Warranty',
                'featured': True,
                'ram': '24GB',
                'storage': '1TB SSD',
                'camera': '1080p FaceTime HD Camera',
                'battery': 'Up to 22 hours',
                'image_url': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400&h=300&fit=crop'
            },
            {
                'name': 'Dell XPS 15',
                'category': 'Laptops',
                'description': 'Premium Windows laptop with 4K display and RTX graphics. Ideal for gaming and content creation.',
                'price': 18000.00,
                'old_price': 20000.00,
                'stock': 6,
                'condition': 'new',
                'brand': 'Dell',
                'model': 'XPS 15',
                'warranty': '3 Years Dell Warranty',
                'featured': True,
                'ram': '32GB DDR5',
                'storage': '2TB NVMe SSD',
                'camera': '720p HD Camera',
                'battery': '86Whr',
                'image_url': 'https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=400&h=300&fit=crop'
            },
            {
                'name': 'AirPods Pro 2nd Gen',
                'category': 'Accessories',
                'description': 'Wireless earbuds with active noise cancellation and spatial audio for immersive listening experience.',
                'price': 1200.00,
                'old_price': 1400.00,
                'stock': 20,
                'condition': 'new',
                'brand': 'Apple',
                'model': 'AirPods Pro 2',
                'warranty': '1 Year Apple Warranty',
                'featured': False,
                'ram': 'N/A',
                'storage': 'N/A',
                'camera': 'N/A',
                'battery': '6 hours (30 hours with case)',
                'image_url': 'https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1?w=400&h=300&fit=crop'
            },
            {
                'name': 'Samsung Galaxy Watch 6',
                'category': 'Gadgets',
                'description': 'Smartwatch with health monitoring and fitness tracking. Advanced health sensors and long battery life.',
                'price': 1800.00,
                'old_price': 2000.00,
                'stock': 15,
                'condition': 'new',
                'brand': 'Samsung',
                'model': 'Galaxy Watch 6',
                'warranty': '1 Year Samsung Warranty',
                'featured': False,
                'ram': '2GB',
                'storage': '16GB',
                'camera': 'N/A',
                'battery': '425mAh (Up to 40 hours)',
                'image_url': 'https://images.unsplash.com/photo-1544117519-31a4b719223d?w=400&h=300&fit=crop'
            },
            {
                'name': 'iPad Pro 12.9-inch',
                'category': 'Gadgets',
                'description': 'Professional tablet with M2 chip and Apple Pencil support. Perfect for artists and professionals.',
                'price': 12000.00,
                'old_price': 13000.00,
                'stock': 7,
                'condition': 'new',
                'brand': 'Apple',
                'model': 'iPad Pro 12.9"',
                'warranty': '1 Year Apple Warranty',
                'featured': True,
                'ram': '8GB',
                'storage': '256GB',
                'camera': '12MP Ultra Wide + 10MP Ultra Wide',
                'battery': 'Up to 10 hours',
                'image_url': 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400&h=300&fit=crop'
            },
            {
                'name': 'Sony WH-1000XM5',
                'category': 'Accessories',
                'description': 'Premium noise-cancelling headphones with 30-hour battery life and exceptional sound quality.',
                'price': 2200.00,
                'old_price': 2500.00,
                'stock': 12,
                'condition': 'new',
                'brand': 'Sony',
                'model': 'WH-1000XM5',
                'warranty': '2 Years Sony Warranty',
                'featured': False,
                'ram': 'N/A',
                'storage': 'N/A',
                'camera': 'N/A',
                'battery': '30 hours',
                'image_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400&h=300&fit=crop'
            },

            # Slightly Used Products
            {
                'name': 'iPhone 14 Pro',
                'category': 'Smartphones',
                'description': 'Excellent condition iPhone 14 Pro, barely used. A16 Bionic chip with advanced camera system.',
                'price': 6500.00,
                'old_price': 7500.00,
                'stock': 3,
                'condition': 'used',
                'brand': 'Apple',
                'model': 'iPhone 14 Pro',
                'warranty': '6 Months Warranty',
                'featured': False,
                'ram': '6GB',
                'storage': '128GB',
                'camera': '48MP Main + 12MP Ultra Wide + 12MP Telephoto',
                'battery': '3200mAh',
                'image_url': 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=400&h=300&fit=crop'
            },
            {
                'name': 'MacBook Air M2',
                'category': 'Laptops',
                'description': 'Lightly used MacBook Air with M2 chip, perfect condition. Ultra-portable with excellent performance.',
                'price': 15000.00,
                'old_price': 18000.00,
                'stock': 2,
                'condition': 'used',
                'brand': 'Apple',
                'model': 'MacBook Air M2',
                'warranty': '6 Months Warranty',
                'featured': False,
                'ram': '16GB',
                'storage': '512GB SSD',
                'camera': '1080p FaceTime HD Camera',
                'battery': 'Up to 18 hours',
                'image_url': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400&h=300&fit=crop'
            },
            {
                'name': 'Samsung Galaxy Tab S9',
                'category': 'Gadgets',
                'description': 'Used Samsung tablet in good condition with S Pen. Perfect for note-taking and media consumption.',
                'price': 8000.00,
                'old_price': 10000.00,
                'stock': 4,
                'condition': 'used',
                'brand': 'Samsung',
                'model': 'Galaxy Tab S9',
                'warranty': '3 Months Warranty',
                'featured': False,
                'ram': '12GB',
                'storage': '256GB',
                'camera': '13MP + 8MP Ultra Wide',
                'battery': '8400mAh',
                'image_url': 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400&h=300&fit=crop'
            },
            {
                'name': 'AirPods 3rd Gen',
                'category': 'Accessories',
                'description': 'Used AirPods in excellent condition, fully functional. Spatial audio and sweat resistance.',
                'price': 800.00,
                'old_price': 1200.00,
                'stock': 8,
                'condition': 'used',
                'brand': 'Apple',
                'model': 'AirPods 3',
                'warranty': '3 Months Warranty',
                'featured': False,
                'ram': 'N/A',
                'storage': 'N/A',
                'camera': 'N/A',
                'battery': '6 hours (30 hours with case)',
                'image_url': 'https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1?w=400&h=300&fit=crop'
            },
            {
                'name': 'Dell Latitude 5520',
                'category': 'Laptops',
                'description': 'Business laptop in good condition, perfect for work. Reliable performance for office tasks.',
                'price': 12000.00,
                'old_price': 15000.00,
                'stock': 3,
                'condition': 'used',
                'brand': 'Dell',
                'model': 'Latitude 5520',
                'warranty': '6 Months Warranty',
                'featured': False,
                'ram': '16GB DDR4',
                'storage': '512GB SSD',
                'camera': '720p HD Camera',
                'battery': '68Whr',
                'image_url': 'https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=400&h=300&fit=crop'
            },
            {
                'name': 'Samsung Galaxy S23',
                'category': 'Smartphones',
                'description': 'Used Samsung phone in excellent condition. Snapdragon 8 Gen 2 with advanced camera system.',
                'price': 5500.00,
                'old_price': 7000.00,
                'stock': 5,
                'condition': 'used',
                'brand': 'Samsung',
                'model': 'Galaxy S23',
                'warranty': '6 Months Warranty',
                'featured': False,
                'ram': '8GB',
                'storage': '256GB',
                'camera': '50MP Main + 12MP Ultra Wide + 10MP Telephoto',
                'battery': '3900mAh',
                'image_url': 'https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=400&h=300&fit=crop'
            }
        ]

        for product_data in products_data:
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

        self.stdout.write(self.style.SUCCESS('Sample data created successfully!')) 