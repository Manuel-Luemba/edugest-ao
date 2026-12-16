from rest_framework import serializers
from .models import FeeCategory, Invoice, Payment

class FeeCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FeeCategory
        fields = '__all__'

class PaymentSerializer(serializers.ModelSerializer):
    received_by_name = serializers.ReadOnlyField(source='received_by.full_name')

    class Meta:
        model = Payment
        fields = '__all__'

class InvoiceSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='student.full_name')
    student_number = serializers.ReadOnlyField(source='student.student_number')
    fee_category_name = serializers.ReadOnlyField(source='fee_category.name')
    academic_year_name = serializers.ReadOnlyField(source='academic_year.name')
    payments = PaymentSerializer(many=True, read_only=True)
    total_due = serializers.ReadOnlyField()
    amount_paid = serializers.ReadOnlyField()
    balance = serializers.ReadOnlyField()

    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_number', 'student', 'student_name', 'student_number',
            'fee_category', 'fee_category_name', 'academic_year',
            'academic_year_name', 'month', 'amount', 'fine_amount',
            'discount_amount', 'total_due', 'amount_paid', 'balance',
            'due_date', 'status', 'created_at', 'payments'
        ]
