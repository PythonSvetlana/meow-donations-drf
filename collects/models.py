import os
from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.db.models.signals import post_delete, pre_save
from django.dispatch import receiver
from django.utils import timezone


def validate_future_date(value):
    if value <= timezone.now():
        raise ValidationError('Дата и время завершения сбора должны быть в будущем.')


class Collect(models.Model):
    OCCASION_CHOICES = [
        ('food', 'Корм на один день'),
        ('parasites', 'Обработка от паразитов'),
        ('sterilization', 'Операция по стерилизации'),
        ('catmobile', 'Один день работы для котомобиля'),
        ('adopt', 'Взять друга из приюта'),
    ]

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='collects',
        verbose_name='Автор сбора',
    )
    title = models.CharField(max_length=255, verbose_name='Название')
    occasion = models.CharField(
        max_length=50,
        choices=OCCASION_CHOICES,
        verbose_name='Повод',
    )
    description = models.TextField(verbose_name='Описание')
    target_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('1.00'))],
        verbose_name='Запланированная сумма (пусто = бесконечный)',
    )
    cover = models.ImageField(
        upload_to='covers/',
        null=True,
        blank=True,
        verbose_name='Обложка',
    )
    end_datetime = models.DateTimeField(
        validators=[validate_future_date],
        verbose_name='Дата и время завершения',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def current_amount(self):
        return sum(p.amount for p in self.payments.all())

    @property
    def donors_count(self):
        return self.payments.count()

    def __str__(self):
        return self.title


class Payment(models.Model):
    collect = models.ForeignKey(
        Collect,
        on_delete=models.CASCADE,
        related_name='payments',
        verbose_name='Сбор',
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Пользователь',
    )
    donor_name = models.CharField(max_length=255, verbose_name='ФИО донатера')
    donor_email = models.EmailField(verbose_name='Email донатера')
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('1.00'))],
        verbose_name='Сумма',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата и время')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.donor_name} - {self.amount} руб."


@receiver(post_delete, sender=Collect)
def delete_cover_on_collect_delete(sender, instance, **kwargs):
    """Удаляет файл обложки с диска при удалении записи сбора из БД (критерий К4)."""
    if instance.cover and os.path.isfile(instance.cover.path):
        os.remove(instance.cover.path)


@receiver(pre_save, sender=Collect)
def delete_old_cover_on_collect_update(sender, instance, **kwargs):
    """Удаляет старый файл обложки при загрузке нового в существующий сбор."""
    if not instance.pk:
        return
    try:
        old_cover = Collect.objects.get(pk=instance.pk).cover
    except Collect.DoesNotExist:
        return
    new_cover = instance.cover
    if old_cover and old_cover != new_cover and os.path.isfile(old_cover.path):
        os.remove(old_cover.path)