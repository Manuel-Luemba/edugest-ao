from rest_framework import viewsets, permissions, status, filters
from rest_framework.response import Response
from rest_framework.decorators import action
from datetime import date
from .models import BookCategory, Book, Loan
from .serializers import BookCategorySerializer, BookSerializer, LoanSerializer

class BookCategoryViewSet(viewsets.ModelViewSet):
    queryset = BookCategory.objects.all().order_by('name')
    serializer_class = BookCategorySerializer
    permission_classes = [permissions.IsAuthenticated]

class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all().select_related('category').order_by('title')
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'author', 'isbn']

class LoanViewSet(viewsets.ModelViewSet):
    queryset = Loan.objects.all().select_related('book', 'student').order_by('-loan_date')
    serializer_class = LoanSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(issued_by=self.request.user)

    @action(detail=True, methods=['post'])
    def return_book(self, request, pk=None):
        loan = self.get_object()
        if loan.status != 'RETURNED':
            loan.status = 'RETURNED'
            loan.return_date = date.today()
            loan.save()
            book = loan.book
            book.available_copies = min(book.total_copies, book.available_copies + 1)
            book.save(update_fields=['available_copies'])
            return Response({'message': 'Livro devolvido com sucesso à biblioteca.'})
        return Response({'message': 'Este empréstimo já se encontrava devolvido.'})
