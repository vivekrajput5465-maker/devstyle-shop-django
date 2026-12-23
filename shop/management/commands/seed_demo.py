from django.core.management.base import BaseCommand
from shop.models import Product


class Command(BaseCommand):
    help = 'Create the three sample products if they are missing.'

    def handle(self, *args, **options):
        data = [
            ('Developer T-shirt', 'Clothing', 'An everyday cotton tee with a developer-inspired design.', '499.00', 30, 'tshirt.jpg'),
            ('Code Hoodie', 'Clothing', 'A comfortable hoodie for late-night coding and everyday wear.', '1299.00', 20, 'hoodie.jpg'),
            ('Coffee & Code Mug', 'Accessories', 'A ceramic mug for your favourite drink at your desk.', '299.00', 40, 'mug.jpg'),
        ]
        for name, category, description, price, stock, image in data:
            Product.objects.get_or_create(name=name, defaults={'category': category, 'description': description, 'price': price, 'stock': stock, 'image': f'shop/images/{image}'})
        self.stdout.write(self.style.SUCCESS('Demo catalogue is ready.'))
