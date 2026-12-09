
from django.core.management.base import BaseCommand
from django.db import transaction

from store.models import Book


class Command(BaseCommand):

    help = 'Load sample academic books into the BookNest catalog'

    books = [

        # ==================================
        # +2 SCIENCE
        # ==================================

        {
            'title': 'Physics for Grade 11',
            'author': 'Curriculum Development Centre',
            'level': 'PLUS_TWO',
            'program_or_grade': 'Grade 11 Science',
            'condition': 'NEW',
            'price': '650.00',
            'original_mrp': '750.00',
            'stock': 15,
            'description': 'Physics textbook for Grade 11 Science students.',
        },

        {
            'title': 'Chemistry for Grade 12',
            'author': 'Curriculum Development Centre',
            'level': 'PLUS_TWO',
            'program_or_grade': 'Grade 12 Science',
            'condition': 'USED_LIKE_NEW',
            'price': '450.00',
            'original_mrp': '600.00',
            'stock': 8,
            'description': 'Chemistry textbook for Grade 12 Science students.',
        },

        {
            'title': 'Biology for Grade 11',
            'author': 'Curriculum Development Centre',
            'level': 'PLUS_TWO',
            'program_or_grade': 'Grade 11 Science',
            'condition': 'USED_GOOD',
            'price': '350.00',
            'original_mrp': '500.00',
            'stock': 10,
            'description': 'Biology textbook covering fundamental concepts.',
        },

        {
            'title': 'Mathematics for Grade 12',
            'author': 'Curriculum Development Centre',
            'level': 'PLUS_TWO',
            'program_or_grade': 'Grade 12 Science',
            'condition': 'NEW',
            'price': '750.00',
            'original_mrp': '850.00',
            'stock': 12,
            'description': 'Mathematics textbook for Grade 12 students.',
        },

        # ==================================
        # +2 MANAGEMENT
        # ==================================

        {
            'title': 'Accountancy for Grade 11',
            'author': 'Curriculum Development Centre',
            'level': 'PLUS_TWO',
            'program_or_grade': 'Grade 11 Management',
            'condition': 'NEW',
            'price': '550.00',
            'original_mrp': '650.00',
            'stock': 14,
            'description': 'Accountancy textbook for Grade 11 Management.',
        },

        {
            'title': 'Business Studies for Grade 12',
            'author': 'Curriculum Development Centre',
            'level': 'PLUS_TWO',
            'program_or_grade': 'Grade 12 Management',
            'condition': 'USED_LIKE_NEW',
            'price': '400.00',
            'original_mrp': '550.00',
            'stock': 7,
            'description': 'Business studies textbook for Grade 12.',
        },

        {
            'title': 'Economics for Grade 11',
            'author': 'Curriculum Development Centre',
            'level': 'PLUS_TWO',
            'program_or_grade': 'Grade 11 Management',
            'condition': 'USED_GOOD',
            'price': '300.00',
            'original_mrp': '450.00',
            'stock': 9,
            'description': 'Introduction to economic concepts and principles.',
        },

        # ==================================
        # B.SC. CSIT
        # ==================================

        {
            'title': 'Database Management Systems',
            'author': 'Raghu Ramakrishnan',
            'level': 'BACHELOR',
            'program_or_grade': 'B.Sc. CSIT 4th Sem',
            'condition': 'NEW',
            'price': '950.00',
            'original_mrp': '1100.00',
            'stock': 6,
            'description': 'Reference book for database management and SQL.',
        },

        {
            'title': 'Operating System Concepts',
            'author': 'Abraham Silberschatz',
            'level': 'BACHELOR',
            'program_or_grade': 'B.Sc. CSIT 5th Sem',
            'condition': 'USED_LIKE_NEW',
            'price': '850.00',
            'original_mrp': '1000.00',
            'stock': 5,
            'description': 'Reference book covering operating system concepts.',
        },

        # ==================================
        # BCA
        # ==================================

        {
            'title': 'Java Programming',
            'author': 'Herbert Schildt',
            'level': 'BACHELOR',
            'program_or_grade': 'BCA 2nd Sem',
            'condition': 'USED_GOOD',
            'price': '500.00',
            'original_mrp': '700.00',
            'stock': 8,
            'description': 'Java programming reference for undergraduate students.',
        },

        # ==================================
        # BIT
        # ==================================

        {
            'title': 'Computer Networks',
            'author': 'Andrew S. Tanenbaum',
            'level': 'BACHELOR',
            'program_or_grade': 'BIT 4th Sem',
            'condition': 'NEW',
            'price': '900.00',
            'original_mrp': '1050.00',
            'stock': 4,
            'description': 'Computer networking concepts and fundamentals.',
        },

        {
            'title': 'Software Engineering',
            'author': 'Ian Sommerville',
            'level': 'BACHELOR',
            'program_or_grade': 'BIT 5th Sem',
            'condition': 'USED_LIKE_NEW',
            'price': '700.00',
            'original_mrp': '850.00',
            'stock': 6,
            'description': 'Software engineering reference for IT students.',
        },
    ]

    @transaction.atomic
    def handle(self, *args, **options):

        created_count = 0
        updated_count = 0

        for book_data in self.books:

            book, created = Book.objects.update_or_create(
                title=book_data['title'],
                program_or_grade=book_data['program_or_grade'],
                defaults={
                    **book_data,
                    'isbn': None,
                    'cover_image': '',
                }
            )

            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Added: {book.title}')
                )
            else:
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'Updated: {book.title}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nCompleted! {created_count} books added, '
                f'{updated_count} books updated.'
            )
        )
