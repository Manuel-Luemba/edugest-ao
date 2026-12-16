from django.db import models
from django.conf import settings
from apps.academic.models import Student

class BookCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="Categoria / Área (ex: Literatura, Ciências)")
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class Book(models.Model):
    title = models.CharField(max_length=200, verbose_name="Título da Obra")
    author = models.CharField(max_length=150, verbose_name="Autor(es)")
    isbn = models.CharField(max_length=30, blank=True, null=True, verbose_name="ISBN / Código de Barras")
    category = models.ForeignKey(BookCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='books')
    edition = models.CharField(max_length=50, blank=True, null=True, verbose_name="Edição / Ano")
    total_copies = models.PositiveIntegerField(default=1, verbose_name="Total de Exemplares")
    available_copies = models.PositiveIntegerField(default=1, verbose_name="Exemplares Disponíveis")
    shelf_location = models.CharField(max_length=50, blank=True, null=True, verbose_name="Estante / Prateleira")

    def __str__(self):
        return f"{self.title} - {self.author} ({self.available_copies}/{self.total_copies} disp.)"

class Loan(models.Model):
    STATUS_CHOICES = [
        ('ACTIVE', 'Em Curso / Emprestado'),
        ('RETURNED', 'Devolvido'),
        ('OVERDUE', 'Em Atraso'),
    ]

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='loans')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='book_loans')
    loan_date = models.DateField(auto_now_add=True, verbose_name="Data do Empréstimo")
    due_date = models.DateField(verbose_name="Data Prevista de Devolução")
    return_date = models.DateField(blank=True, null=True, verbose_name="Data Efetiva de Devolução")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE')
    issued_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and self.book.available_copies > 0:
            self.book.available_copies -= 1
            self.book.save(update_fields=['available_copies'])
        elif self.status == 'RETURNED' and self.return_date:
            # If newly returned
            pass

    def __str__(self):
        return f"{self.book.title} -> {self.student.full_name} ({self.status})"
