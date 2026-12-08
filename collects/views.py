from decimal import Decimal
from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail
from django.db.models import Count, DecimalField, Prefetch, Sum, Value
from django.db.models.functions import Coalesce
from rest_framework import viewsets
from rest_framework.response import Response

from .models import Collect, Payment
from .serializers import CollectSerializer, PaymentSerializer


class CollectViewSet(viewsets.ModelViewSet):
    serializer_class = CollectSerializer

    def get_queryset(self):
        return (
            Collect.objects.select_related('author')
            .prefetch_related(
                Prefetch(
                    'payments',
                    queryset=Payment.objects.select_related('user').order_by('-created_at'),
                )
            )
            .annotate(
                annotated_current_amount=Coalesce(
                    Sum('payments__amount'),
                    Value(Decimal('0.00'), output_field=DecimalField()),
                ),
                annotated_donors_count=Count('payments'),
            )
            .order_by('-created_at')
        )

    def list(self, request, *args, **kwargs):
        cache_key = 'collects_list'
        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data)

        response = super().list(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=300)
        return response

    def retrieve(self, request, *args, **kwargs):
        cache_key = f"collect_detail_{kwargs['pk']}"
        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return Response(cached_data)

        response = super().retrieve(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=300)
        return response

    def perform_create(self, serializer):
        collect = serializer.save()
        cache.delete('collects_list')
        if collect.author and collect.author.email:
            send_mail(
                subject='Групповой сбор успешно создан!',
                message=f'Ваш сбор "{collect.title}" успешно опубликован в сервисе Мяу-мяу.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[collect.author.email],
                fail_silently=True,
            )

    def perform_update(self, serializer):
        collect = serializer.save()
        cache.delete('collects_list')
        cache.delete(f'collect_detail_{collect.id}')

    def perform_destroy(self, instance):
        collect_id = instance.id
        instance.delete()
        cache.delete('collects_list')
        cache.delete(f'collect_detail_{collect_id}')


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related('collect', 'user').all()
    serializer_class = PaymentSerializer

    def perform_create(self, serializer):
        payment = serializer.save()
        # Инвалидация кэша для достоверности данных при GET-запросах
        cache.delete('collects_list')
        cache.delete(f'collect_detail_{payment.collect.id}')

        send_mail(
            subject='Спасибо за пожертвование!',
            message=(
                f'Здравствуйте, {payment.donor_name}!\n'
                f'Ваш платёж на сумму {payment.amount} руб. в сбор '
                f'"{payment.collect.title}" успешно получен.'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[payment.donor_email],
            fail_silently=True,
        )