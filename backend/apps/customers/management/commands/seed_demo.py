import os
from django.core.management.base import BaseCommand
from django_tenants.utils import schema_context
from apps.customers.models import Client, Domain
from apps.authentication.models import User
from apps.academic.models import (
    AcademicYear, Term, Course, GradeLevel,
    Subject, Classroom, ClassroomSubject, Student, Enrollment
)
from apps.evaluations.models import EvaluationType, Grade, Attendance
from apps.finance.models import FeeCategory, Invoice, Payment
from decimal import Decimal
from datetime import date, timedelta

class Command(BaseCommand):
    help = 'Seeds initial public tenant, sample school tenant and demo data'

    def handle(self, *args, **options):
        self.stdout.write("Configuring Public Tenant...")
        # 1. Public Tenant
        public_tenant, created = Client.objects.get_or_create(
            schema_name='public',
            defaults={
                'name': 'EduGest SaaS Platform',
                'slug': 'public',
                'academic_system': 'TRIMESTRAL',
                'plan': 'ENTERPRISE',
                'is_active': True
            }
        )
        if created:
            Domain.objects.create(
                domain='localhost',
                tenant=public_tenant,
                is_primary=True
            )
            # Create SaaS Superadmin
            if not User.objects.filter(username='admin').exists():
                User.objects.create_superuser(
                    username='admin',
                    email='admin@edugest.com',
                    password='admin',
                    first_name='Super',
                    last_name='Admin',
                    role='SUPERADMIN'
                )
            self.stdout.write(self.style.SUCCESS("Public tenant and superadmin created (user: admin, pass: admin)"))

        # 2. Demo Tenant 1: Colégio Esperança
        self.stdout.write("Configuring Demo School Tenant: Colégio Esperança...")
        escola_tenant, created = Client.objects.get_or_create(
            schema_name='colegio_esperanca',
            defaults={
                'name': 'Colégio Esperança Internacional',
                'slug': 'esperanca',
                'email': 'contato@colegioesperanca.edu',
                'phone': '+244 923 000 111',
                'address': 'Av. 21 de Janeiro, Luanda',
                'academic_system': 'TRIMESTRAL',
                'currency': 'AOA',
                'plan': 'PRO',
                'is_active': True
            }
        )
        if created:
            Domain.objects.create(
                domain='esperanca.localhost',
                tenant=escola_tenant,
                is_primary=True
            )
            self.stdout.write(self.style.SUCCESS("Colégio Esperança tenant created!"))

        # Populate inside Colégio Esperança schema
        with schema_context('colegio_esperanca'):
            self.stdout.write("Seeding data inside schema: colegio_esperanca...")

            # 1. School Admin
            admin_user, _ = User.objects.get_or_create(
                username='diretor',
                defaults={
                    'email': 'diretor@colegioesperanca.edu',
                    'first_name': 'Manuel',
                    'last_name': 'Diretor',
                    'role': 'ADMIN',
                    'is_staff': True
                }
            )
            admin_user.set_password('123456')
            admin_user.save()

            # 2. Teachers
            prof_silva, _ = User.objects.get_or_create(
                username='prof.silva',
                defaults={
                    'email': 'silva@colegioesperanca.edu',
                    'first_name': 'António',
                    'last_name': 'Silva',
                    'role': 'TEACHER',
                    'phone': '+244 924 111 222'
                }
            )
            prof_silva.set_password('123456')
            prof_silva.save()

            prof_maria, _ = User.objects.get_or_create(
                username='prof.maria',
                defaults={
                    'email': 'maria@colegioesperanca.edu',
                    'first_name': 'Maria',
                    'last_name': 'Fernandes',
                    'role': 'TEACHER',
                    'phone': '+244 925 333 444'
                }
            )
            prof_maria.set_password('123456')
            prof_maria.save()

            # 3. Academic Year & Terms
            year_2026, _ = AcademicYear.objects.get_or_create(
                name='2026/2027',
                defaults={
                    'start_date': date(2026, 2, 1),
                    'end_date': date(2026, 12, 15),
                    'is_current': True
                }
            )

            t1, _ = Term.objects.get_or_create(
                academic_year=year_2026,
                order=1,
                defaults={
                    'name': '1º Trimestre',
                    'start_date': date(2026, 2, 1),
                    'end_date': date(2026, 5, 15),
                    'is_closed': False
                }
            )
            t2, _ = Term.objects.get_or_create(
                academic_year=year_2026,
                order=2,
                defaults={
                    'name': '2º Trimestre',
                    'start_date': date(2026, 5, 20),
                    'end_date': date(2026, 8, 30),
                    'is_closed': False
                }
            )
            t3, _ = Term.objects.get_or_create(
                academic_year=year_2026,
                order=3,
                defaults={
                    'name': '3º Trimestre',
                    'start_date': date(2026, 9, 10),
                    'end_date': date(2026, 12, 15),
                    'is_closed': False
                }
            )

            # 4. Courses & Grade Levels
            course_sec, _ = Course.objects.get_or_create(
                name='Ensino Secundário Geral',
                defaults={'code': 'ESG', 'description': 'Ciências Físicas e Biológicas'}
            )
            course_inf, _ = Course.objects.get_or_create(
                name='Técnico de Informática',
                defaults={'code': 'TI', 'description': 'Desenvolvimento de Sistemas e Redes'}
            )

            classe_10, _ = GradeLevel.objects.get_or_create(course=course_sec, name='10ª Classe', defaults={'order': 10})
            classe_11, _ = GradeLevel.objects.get_or_create(course=course_sec, name='11ª Classe', defaults={'order': 11})
            classe_12, _ = GradeLevel.objects.get_or_create(course=course_sec, name='12ª Classe', defaults={'order': 12})

            # 5. Subjects
            sub_mat, _ = Subject.objects.get_or_create(name='Matemática', defaults={'code': 'MAT'})
            sub_port, _ = Subject.objects.get_or_create(name='Língua Portuguesa', defaults={'code': 'LPORT'})
            sub_fis, _ = Subject.objects.get_or_create(name='Física', defaults={'code': 'FIS'})
            sub_qui, _ = Subject.objects.get_or_create(name='Química', defaults={'code': 'QUI'})
            sub_inf, _ = Subject.objects.get_or_create(name='Introdução à Programação', defaults={'code': 'PROG'})

            # 6. Classrooms
            turma_10a, _ = Classroom.objects.get_or_create(
                academic_year=year_2026,
                grade_level=classe_10,
                name='Turma A',
                defaults={
                    'shift': 'MANHA',
                    'room_number': 'Sala 12',
                    'capacity': 40,
                    'head_teacher': prof_silva
                }
            )

            turma_11b, _ = Classroom.objects.get_or_create(
                academic_year=year_2026,
                grade_level=classe_11,
                name='Turma B',
                defaults={
                    'shift': 'TARDE',
                    'room_number': 'Sala 05',
                    'capacity': 35,
                    'head_teacher': prof_maria
                }
            )

            # 7. Classroom Subjects
            cs_mat, _ = ClassroomSubject.objects.get_or_create(classroom=turma_10a, subject=sub_mat, defaults={'teacher': prof_silva, 'workload_hours': 5})
            cs_port, _ = ClassroomSubject.objects.get_or_create(classroom=turma_10a, subject=sub_port, defaults={'teacher': prof_maria, 'workload_hours': 4})
            cs_fis, _ = ClassroomSubject.objects.get_or_create(classroom=turma_10a, subject=sub_fis, defaults={'teacher': prof_silva, 'workload_hours': 3})

            # 8. Evaluation Types
            et_mac, _ = EvaluationType.objects.get_or_create(code='MAC', defaults={'name': 'Média de Avaliação Contínua', 'weight': Decimal('1.0'), 'order': 1})
            et_pp, _ = EvaluationType.objects.get_or_create(code='PP', defaults={'name': 'Prova do Professor (PP)', 'weight': Decimal('1.0'), 'order': 2})
            et_pt, _ = EvaluationType.objects.get_or_create(code='PT', defaults={'name': 'Prova Trimestral (PT)', 'weight': Decimal('2.0'), 'order': 3})

            # 9. Students & Enrollments
            students_data = [
                ('2026001', 'Lucas Gabriel Baptista', 'M', 'l.baptista', '923111001', 'Adão Baptista'),
                ('2026002', 'Beatriz Rosa Domingos', 'F', 'b.domingos', '923111002', 'Rosa Domingos'),
                ('2026003', 'Carlos Eduardo dos Santos', 'M', 'c.santos', '923111003', 'Eduardo dos Santos'),
                ('2026004', 'Daniela Luísa Miguel', 'F', 'd.miguel', '923111004', 'Luísa Miguel'),
                ('2026005', 'Edmilson Garcia Afonso', 'M', 'e.afonso', '923111005', 'Garcia Afonso'),
            ]

            enrollments = []
            for num, name, gender, user_str, phone, p_name in students_data:
                u, _ = User.objects.get_or_create(
                    username=user_str,
                    defaults={'first_name': name.split()[0], 'last_name': name.split()[-1], 'role': 'STUDENT'}
                )
                u.set_password('123456')
                u.save()

                s, _ = Student.objects.get_or_create(
                    student_number=num,
                    defaults={
                        'user': u,
                        'full_name': name,
                        'gender': gender,
                        'birth_date': date(2009, 5, 12),
                        'parent_name': p_name,
                        'parent_phone': phone,
                        'address': 'Luanda, Angola'
                    }
                )

                enr, _ = Enrollment.objects.get_or_create(
                    student=s,
                    classroom=turma_10a,
                    academic_year=year_2026,
                    defaults={'status': 'ACTIVE'}
                )
                enrollments.append(enr)

            # 10. Sample Grades (Matemática e Língua Portuguesa)
            sample_grades = [
                (enrollments[0], cs_mat, et_mac, Decimal('16.0')),
                (enrollments[0], cs_mat, et_pp, Decimal('14.5')),
                (enrollments[0], cs_mat, et_pt, Decimal('15.0')),
                (enrollments[1], cs_mat, et_mac, Decimal('18.0')),
                (enrollments[1], cs_mat, et_pp, Decimal('17.5')),
                (enrollments[1], cs_mat, et_pt, Decimal('19.0')),
                (enrollments[2], cs_mat, et_mac, Decimal('11.0')),
                (enrollments[2], cs_mat, et_pp, Decimal('9.5')),
                (enrollments[2], cs_mat, et_pt, Decimal('10.0')),
                (enrollments[3], cs_mat, et_mac, Decimal('14.0')),
                (enrollments[3], cs_mat, et_pp, Decimal('13.0')),
                (enrollments[3], cs_mat, et_pt, Decimal('15.5')),
            ]
            for enr, cs, et, score in sample_grades:
                Grade.objects.update_or_create(
                    enrollment=enr,
                    classroom_subject=cs,
                    term=t1,
                    evaluation_type=et,
                    defaults={'score': score, 'recorded_by': prof_silva}
                )

            # 11. Finance
            fee_propina, _ = FeeCategory.objects.get_or_create(
                name='Propina Mensal - 10ª Classe',
                defaults={'default_amount': Decimal('28000.00'), 'is_recurring': True}
            )
            fee_matricula, _ = FeeCategory.objects.get_or_create(
                name='Taxa de Matrícula e Confirmação',
                defaults={'default_amount': Decimal('35000.00'), 'is_recurring': False}
            )

            # Create invoices for February & March
            for enr in enrollments:
                inv_fev, _ = Invoice.objects.get_or_create(
                    student=enr.student,
                    fee_category=fee_propina,
                    academic_year=year_2026,
                    month=2,
                    defaults={
                        'amount': Decimal('28000.00'),
                        'due_date': date(2026, 2, 10),
                        'status': 'PAID'
                    }
                )
                if not inv_fev.payments.exists():
                    Payment.objects.create(
                        invoice=inv_fev,
                        amount_paid=Decimal('28000.00'),
                        payment_method='MULTICAIXA_EXPRESS',
                        transaction_ref=f"MCX-{enr.student.student_number}-FEV",
                        notes='Pago via Multicaixa Express'
                    )

                # March invoice (Pending or Overdue)
                inv_mar, _ = Invoice.objects.get_or_create(
                    student=enr.student,
                    fee_category=fee_propina,
                    academic_year=year_2026,
                    month=3,
                    defaults={
                        'amount': Decimal('28000.00'),
                        'due_date': date(2026, 3, 10),
                        'status': 'PENDING'
                    }
                )

            self.stdout.write(self.style.SUCCESS("All demo data for Colégio Esperança seeded successfully!"))
