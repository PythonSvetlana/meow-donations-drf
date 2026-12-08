from datetime import timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Collect


class CollectAndPaymentAPITests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='test_author',
            email='author@meow.ru',
        )
        self.collect = Collect.objects.create(
            author=self.user,
            title='Корм на один день',
            occasion='food',
            description='Тестовое описание сбора',
            target_amount=Decimal('10000.00'),
            end_datetime=timezone.now() + timedelta(days=15),
        )

    def test_get_collects_list(self):
        response = self.client.get('/api/collects/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Корм на один день')

    def test_create_collect_with_invalid_date_fails(self):
        payload = {
            'author': self.user.id,
            'title': 'Просроченный сбор',
            'occasion': 'food',
            'description': 'Описание',
            'target_amount': '5000.00',
            'end_datetime': (timezone.now() - timedelta(days=1)).isoformat(),
        }
        response = self.client.post('/api/collects/', payload, format='json')
        self.assertEqual(response.status_code, 400)

    def test_create_collect_with_negative_amount_fails(self):
        payload = {
            'author': self.user.id,
            'title': 'Некорректная сумма',
            'occasion': 'food',
            'description': 'Описание',
            'target_amount': '-100.00',
            'end_datetime': (timezone.now() + timedelta(days=10)).isoformat(),
        }
        response = self.client.post('/api/collects/', payload, format='json')
        self.assertEqual(response.status_code, 400)

    def test_create_payment_and_recalculate_collect(self):
        payload = {
            'collect': self.collect.id,
            'donor_name': 'Анна Смирнова',
            'donor_email': 'anna@example.com',
            'amount': '1500.00',
        }
        response = self.client.post('/api/payments/', payload, format='json')
        self.assertEqual(response.status_code, 201)

        detail = self.client.get(f'/api/collects/{self.collect.id}/')
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(Decimal(detail.data['current_amount']), Decimal('1500.00'))
        self.assertEqual(detail.data['donors_count'], 1)