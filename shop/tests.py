from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Order, Product


class ShopTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(name='Test Hoodie', category='Clothing', description='Soft hoodie', price='499.00', stock=3, image='shop/images/hoodie.jpg')
        self.user = get_user_model().objects.create_user(username='customer', password='DemoOnly-Test-812')
        self.other = get_user_model().objects.create_user(username='other', password='DemoOnly-Test-913')

    def test_home_search_and_product_page(self):
        self.assertContains(self.client.get(reverse('home')), 'Test Hoodie')
        self.assertNotContains(self.client.get(reverse('home'), {'q': 'nonexistent'}), 'Test Hoodie')
        self.assertContains(self.client.get(reverse('product_detail', args=[self.product.pk])), 'Soft hoodie')

    def test_registration(self):
        response = self.client.post(reverse('register'), {'username': 'newstudent', 'password1': 'Unique-Demo-6843', 'password2': 'Unique-Demo-6843'})
        self.assertRedirects(response, reverse('home'))
        self.assertTrue(get_user_model().objects.filter(username='newstudent').exists())

    def test_login_logout(self):
        self.assertRedirects(self.client.post(reverse('login'), {'username': 'customer', 'password': 'DemoOnly-Test-812'}), reverse('home'))
        self.assertRedirects(self.client.post(reverse('logout')), reverse('home'))

    def test_cart_update_and_remove(self):
        self.client.post(reverse('add_to_cart', args=[self.product.pk]))
        self.client.post(reverse('update_cart', args=[self.product.pk]), {'quantity': 2})
        self.assertContains(self.client.get(reverse('cart')), '998.00')
        self.client.post(reverse('update_cart', args=[self.product.pk]), {'quantity': 0})
        self.assertContains(self.client.get(reverse('cart')), 'Your cart is empty')

    def test_cart_stock_limit(self):
        self.client.post(reverse('add_to_cart', args=[self.product.pk]))
        self.client.post(reverse('update_cart', args=[self.product.pk]), {'quantity': 100})
        self.assertEqual(self.client.session['cart'][str(self.product.pk)], 1)

    def test_checkout_requires_login(self):
        self.assertEqual(self.client.get(reverse('checkout')).status_code, 302)

    def test_checkout_order_and_stock(self):
        self.client.force_login(self.user)
        self.client.post(reverse('add_to_cart', args=[self.product.pk]))
        self.client.post(reverse('update_cart', args=[self.product.pk]), {'quantity': 2})
        response = self.client.post(reverse('checkout'), {'full_name': 'Demo Customer', 'phone': '9000000000', 'address': 'Test address'})
        order = Order.objects.get(user=self.user)
        self.assertRedirects(response, reverse('order_detail', args=[order.pk]))
        self.assertEqual(order.total, Decimal('998.00'))
        self.assertEqual(order.items.get().quantity, 2)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 1)
        self.assertEqual(self.client.session['cart'], {})
        self.assertContains(self.client.get(reverse('orders')), f'Order #{order.pk}')
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('order_detail', args=[order.pk])).status_code, 404)

    def test_changed_stock_prevents_order(self):
        self.client.force_login(self.user)
        self.client.post(reverse('add_to_cart', args=[self.product.pk]))
        Product.objects.filter(pk=self.product.pk).update(stock=0)
        response = self.client.post(reverse('checkout'), {'full_name': 'Demo Customer', 'phone': '9000000000', 'address': 'Test address'})
        self.assertRedirects(response, reverse('cart'))
        self.assertEqual(Order.objects.count(), 0)

    def test_admin_requires_staff(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get('/admin/').status_code, 302)
        admin = get_user_model().objects.create_superuser('testadmin', 'test@example.com', 'DemoOnly-Test-974')
        self.client.force_login(admin)
        self.assertEqual(self.client.get('/admin/').status_code, 200)
