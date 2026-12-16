from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Sum, Count, Q
from decimal import Decimal
from datetime import date, datetime
from .models import FeeCategory, Invoice, Payment
from .serializers import FeeCategorySerializer, InvoiceSerializer, PaymentSerializer
from apps.academic.models import Student, Enrollment, AcademicYear

class FeeCategoryViewSet(viewsets.ModelViewSet):
    queryset = FeeCategory.objects.all().order_by('name')
    serializer_class = FeeCategorySerializer
    permission_classes = [permissions.IsAuthenticated]

class InvoiceViewSet(viewsets.ModelViewSet):
    queryset = Invoice.objects.all().select_related('student', 'fee_category', 'academic_year').order_by('-due_date')
    serializer_class = InvoiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = self.queryset
        student_id = self.request.query_params.get('student')
        if student_id:
            qs = qs.filter(student_id=student_id)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        month = self.request.query_params.get('month')
        if month:
            qs = qs.filter(month=month)
        return qs

    @action(detail=False, methods=['get'])
    def metrics(self, request):
        """Financial metrics and KPIs for the school dashboard"""
        today = date.today()
        # Mark overdue invoices
        Invoice.objects.filter(status='PENDING', due_date__lt=today).update(status='OVERDUE')

        total_billed = Invoice.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        total_paid = Payment.objects.aggregate(total=Sum('amount_paid'))['total'] or Decimal('0.00')
        overdue_invoices = Invoice.objects.filter(status='OVERDUE').count()
        pending_invoices = Invoice.objects.filter(status='PENDING').count()
        paid_invoices = Invoice.objects.filter(status='PAID').count()

        return Response({
            'total_billed': float(total_billed),
            'total_paid': float(total_paid),
            'total_outstanding': float(total_billed - total_paid),
            'counts': {
                'paid': paid_invoices,
                'pending': pending_invoices,
                'overdue': overdue_invoices,
            }
        })

    @action(detail=False, methods=['get'])
    def daily_closing(self, request):
        """
        Relatório oficial de Fecho de Caixa Diário da Tesouraria.
        Permite filtrar por ?date=YYYY-MM-DD (padrão: hoje).
        """
        target_date_str = request.query_params.get('date')
        if target_date_str:
            try:
                target_date = datetime.strptime(target_date_str, '%Y-%m-%d').date()
            except ValueError:
                target_date = date.today()
        else:
            target_date = date.today()

        payments = Payment.objects.filter(payment_date=target_date).select_related(
            'invoice__student', 'invoice__fee_category', 'received_by'
        ).order_by('id')

        by_method = {}
        for p in payments:
            method_label = p.get_payment_method_display()
            if method_label not in by_method:
                by_method[method_label] = {
                    'count': 0,
                    'total': Decimal('0.00'),
                    'method_code': p.payment_method
                }
            by_method[method_label]['count'] += 1
            by_method[method_label]['total'] += p.amount_paid

        total_day = sum(p.amount_paid for p in payments) if payments else Decimal('0.00')

        payments_data = [
            {
                'id': p.id,
                'receipt_number': p.receipt_number,
                'student_name': p.invoice.student.full_name,
                'student_number': p.invoice.student.student_number,
                'fee_name': p.invoice.fee_category.name,
                'amount': float(p.amount_paid),
                'method': p.get_payment_method_display(),
                'method_code': p.payment_method,
                'ref': p.transaction_ref or 'N/A',
                'cashier': p.received_by.full_name if p.received_by else 'Sistema',
            }
            for p in payments
        ]

        summary_methods = [
            {
                'method': k,
                'count': v['count'],
                'total': float(v['total']),
                'method_code': v['method_code']
            }
            for k, v in by_method.items()
        ]

        tenant = getattr(request, 'tenant', None)
        return Response({
            'date': target_date.strftime('%Y-%m-%d'),
            'date_formatted': target_date.strftime('%d/%m/%Y'),
            'school_name': tenant.name if tenant else 'Colégio Esperança',
            'school_currency': tenant.currency if tenant else 'Kz',
            'total_amount': float(total_day),
            'total_transactions': payments.count(),
            'by_method': summary_methods,
            'transactions': payments_data
        })

    @action(detail=False, methods=['post'])
    def generate_monthly(self, request):
        """
        Gera faturas mensais em lote para alunos:
        {
            "academic_year": 1,
            "fee_category": 1,
            "month": 3,
            "due_date": "2026-03-10",
            "amount": 25000.00
        }
        """
        data = request.data
        year_id = data.get('academic_year')
        fee_cat_id = data.get('fee_category')
        month = data.get('month')
        due_date = data.get('due_date')
        amount = Decimal(str(data.get('amount', '0.00')))

        enrollments = Enrollment.objects.filter(academic_year_id=year_id, status='ACTIVE').select_related('student')
        created_count = 0

        for enr in enrollments:
            # Check if invoice already exists
            existing = Invoice.objects.filter(
                student=enr.student,
                fee_category_id=fee_cat_id,
                academic_year_id=year_id,
                month=month
            ).first()

            if not existing:
                Invoice.objects.create(
                    student=enr.student,
                    fee_category_id=fee_cat_id,
                    academic_year_id=year_id,
                    month=month,
                    amount=amount,
                    due_date=due_date,
                    status='PENDING'
                )
                created_count += 1

        return Response({'message': f'{created_count} faturas/mensalidades emitidas com sucesso.'})

class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all().select_related('invoice__student', 'received_by').order_by('-payment_date', '-id')
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        payment = serializer.save(received_by=self.request.user)

        # Registo no Rasto Central de Auditoria
        try:
            from apps.audit.utils import log_event
            log_event(
                request=self.request,
                action='CREATE',
                module='FINANCE',
                description=f"Liquidação de propina ({payment.amount_paid:,.0f} Kz) para o aluno {payment.invoice.student.full_name}. Recibo Nº {payment.receipt_number}.",
                target_entity='Recibo de Pagamento',
                target_id=payment.receipt_number
            )
        except Exception as e:
            pass

        # Disparo de Notificação Automática (SMS / WhatsApp) ao Encarregado
        try:
            from apps.communications.notifications import send_tuition_payment_sms
            student = payment.invoice.student
            phone = student.parent_phone or '+244 923 000 000'
            tenant = getattr(self.request, 'tenant', None)
            school_name = tenant.name if tenant else 'Colégio Esperança'
            send_tuition_payment_sms(
                phone=phone,
                student_name=student.full_name,
                amount=payment.amount_paid,
                receipt_number=payment.receipt_number,
                school_name=school_name
            )
        except Exception as e:
            pass
