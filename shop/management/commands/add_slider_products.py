from django.core.management.base import BaseCommand
from shop.models import Product

class Command(BaseCommand):
    help = 'Mark a few products as show_in_slider for slider testing, with promo text and discounts.'

    def handle(self, *args, **options):
        products = Product.objects.filter(available=True)[:5]
        for i, product in enumerate(products):
            product.show_in_slider = True
            # Add promo text and simulate a discount for some products
            if i == 0:
                product.promo_text = '🔥 Limited Time Promo!'
            elif i == 1:
                product.promo_text = '💥 Big Discount!'
                product.old_price = product.price + 500  # Simulate a discount
            elif i == 2:
                product.promo_text = '🆕 New Arrival!'
            elif i == 3:
                product.promo_text = '⬇️ Download Our App & Save!'
            else:
                product.promo_text = ''
            product.save()
            self.stdout.write(self.style.SUCCESS(f'Product "{product.name}" marked for slider with promo: {product.promo_text}'))
        if not products:
            self.stdout.write(self.style.WARNING('No available products found to mark for slider.')) 