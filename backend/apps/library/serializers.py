from rest_framework import serializers
from .models import BookCategory, Book, Loan

class BookCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BookCategory
        fields = '__all__'

class BookSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')

    class Meta:
        model = Book
        fields = '__all__'

class LoanSerializer(serializers.ModelSerializer):
    book_title = serializers.ReadOnlyField(source='book.title')
    student_name = serializers.ReadOnlyField(source='student.full_name')
    student_number = serializers.ReadOnlyField(source='student.student_number')

    class Meta:
        model = Loan
        fields = '__all__'
