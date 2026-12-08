import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from collects.models import Collect, Payment


class Command(BaseCommand):
    help = 'Наполнение БД моковыми данными (несколько тысяч записей)'

    def handle(self, *args, **kwargs):
        if Collect.objects.exists():
            self.stdout.write('База уже содержит данные.')
            return

        admin_user, _ = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'info@meow-service.ru', 'first_name': 'Фонд', 'last_name': 'Мяу-мяу'}
        )

        # Поводы и обложки соответствуют вложениям №3 - №7
        initial_collects = [
            {
                'title': 'Корм на один день для хвостатых',
                'occasion': 'food',
                'description': 'Сытый кот — довольный кот! Помогите обеспечить миски полным кормом.',
                'target_amount': 50000,
                'cover': 'covers/img3.png',
            },
            {
                'title': 'Обработка от паразитов',
                'occasion': 'parasites',
                'description': 'Средства для защиты от клещей и блох для наших подопечных.',
                'target_amount': 35000,
                'cover': 'covers/img4.png',
            },
            {
                'title': 'Операция по стерилизации',
                'occasion': 'sterilization',
                'description': 'Забота о здоровье и сокращении числа бездомных животных.',
                'target_amount': 80000,
                'cover': 'covers/img5.png',
            },
            {
                'title': 'Один день работы для котомобиля',
                'occasion': 'catmobile',
                'description': 'Бензин и обслуживание для выездов к питомцам и доставки в клиники.',
                'target_amount': 40000,
                'cover': 'covers/img6.png',
            },
            {
                'title': 'Взять друга из приюта',
                'occasion': 'adopt',
                'description': 'Помощь в подготовке приданого и документов для отправки котика домой.',
                'target_amount': None,  # Бесконечный сбор
                'cover': 'covers/img7.png',
            },
        ]

        collect_objs = []
        for item in initial_collects:
            c = Collect.objects.create(
                author=admin_user,
                title=item['title'],
                occasion=item['occasion'],
                description=item['description'],
                target_amount=item['target_amount'],
                cover=item['cover'],
                end_datetime=timezone.now() + timedelta(days=60)
            )
            collect_objs.append(c)

        names = ['Анна Смирнова', 'Иван Петров', 'Елена Соколова', 'Дмитрий Волков', 'Мария Козлова']
        payments_to_create = []
        for i in range(3000):
            name = random.choice(names)
            payments_to_create.append(
                Payment(
                    collect=random.choice(collect_objs),
                    donor_name=f"{name} #{i+1}",
                    donor_email=f"donor{i+1}@example.com",
                    amount=random.choice([300, 500, 1000, 1500, 3000])
                )
            )

        Payment.objects.bulk_create(payments_to_create)
        self.stdout.write(self.style.SUCCESS('Успешно создано 5 сборов и 3000 платежей!'))