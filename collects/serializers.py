from rest_framework import serializers
from .models import Collect, Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            'id',
            'collect',
            'user',
            'donor_name',
            'donor_email',
            'amount',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class CollectSerializer(serializers.ModelSerializer):
    current_amount = serializers.DecimalField(
        source='annotated_current_amount',
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )
    donors_count = serializers.IntegerField(
        source='annotated_donors_count',
        read_only=True,
    )
    payments = PaymentSerializer(many=True, read_only=True)
    occasion_display = serializers.CharField(
        source='get_occasion_display',
        read_only=True,
    )

    class Meta:
        model = Collect
        fields = [
            'id',
            'author',
            'title',
            'occasion',
            'occasion_display',
            'description',
            'target_amount',
            'current_amount',
            'donors_count',
            'cover',
            'end_datetime',
            'payments',
        ]