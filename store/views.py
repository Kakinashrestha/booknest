from django.db.models import (
    Q,
    Sum,
    Case,
    When,
    Value,
    IntegerField,
)

from django.shortcuts import render, get_object_or_404, redirect

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Book, CartItem
from .forms import UserRegistrationForm



def get_cart_count(user):
    """Return the total quantity of books in the user's cart."""
    if user.is_authenticated:
        return (
            CartItem.objects.filter(user=user)
            .aggregate(total=Sum('quantity'))['total'] or 0
        )
    return 0


def home(request):
    """Display the homepage and latest available books."""

    latest_books = Book.objects.filter(
        stock__gt=0
    ).order_by('-created_at')[:8]

    context = {
        'latest_books': latest_books,
        'cart_count': get_cart_count(request.user),
    }

    return render(request, 'store/home.html', context)


def book_list(request):
    """Display books with search, filtering, and sorting."""

    books = Book.objects.filter(stock__gt=0)

    # Search by title, author, or program/grade.
    search_query = request.GET.get('q', '').strip()

    if search_query:
        books = books.filter(
            Q(title__icontains=search_query)
            | Q(author__icontains=search_query)
            | Q(program_or_grade__icontains=search_query)
        )

    # Filter by academic level.
    selected_level = request.GET.get('level', '')

    valid_levels = ['PLUS_TWO', 'BACHELOR', 'GENERAL']

    if selected_level in valid_levels:
        books = books.filter(level=selected_level)

    # Filter by book condition.
    selected_condition = request.GET.get('condition', '')

    valid_conditions = [
        'NEW',
        'USED_LIKE_NEW',
        'USED_GOOD',
    ]

    if selected_condition in valid_conditions:
        books = books.filter(condition=selected_condition)

    # Sorting.
    sort_by = request.GET.get('sort', 'newest')

    if sort_by == 'price_asc':
        books = books.order_by('price')

    elif sort_by == 'price_desc':
        books = books.order_by('-price')

    else:
        sort_by = 'newest'
        books = books.order_by('-created_at')

    context = {
        'books': books,
        'search_query': search_query,
        'selected_level': selected_level,
        'selected_condition': selected_condition,
        'sort_by': sort_by,
        'cart_count': get_cart_count(request.user),
    }

    return render(request, 'store/book_list.html', context)


def book_detail(request, pk):
    """Display a book's details and related recommendations."""

    book = get_object_or_404(Book, pk=pk)

    # Find related books and cheaper used alternatives.
    recommendation_filter = (
        Q(level=book.level)
        | Q(title__iexact=book.title)
    )

    if book.program_or_grade:
        recommendation_filter |= Q(
            program_or_grade=book.program_or_grade
        )

    related_books = (
        Book.objects.filter(
            recommendation_filter,
            stock__gt=0,
        )
        .exclude(pk=book.pk)
        .annotate(
            recommendation_priority=Case(
                When(
                    program_or_grade=book.program_or_grade,
                    then=Value(0),
                ),
                When(
                    level=book.level,
                    then=Value(1),
                ),
                When(
                    title__iexact=book.title,
                    condition__in=['USED_LIKE_NEW', 'USED_GOOD'],
                    price__lt=book.price,
                    then=Value(2),
                ),
                default=Value(3),
                output_field=IntegerField(),
            )
        )
        .order_by('recommendation_priority', '-created_at')[:4]
    )

    savings = max(
        book.original_mrp - book.price,
        0,
    )

    context = {
        'book': book,
        'related_books': related_books,
        'savings': savings,
        'cart_count': get_cart_count(request.user),
    }

    return render(request, 'store/book_detail.html', context)



# ==============================
# USER AUTHENTICATION VIEWS
# ==============================

def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            login(request, user)

            messages.success(
                request,
                'Your BookNest account has been created successfully!'
            )

            return redirect('store:home')

    else:
        form = UserRegistrationForm()

    return render(request, 'store/register.html', {
        'form': form,
    })


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        for field in form.fields.values():
            field.widget.attrs.update({
                'class': 'form-control'
            })

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                f'Welcome back, {user.username}!'
            )

            next_url = (
                request.POST.get('next')
                or request.GET.get('next')
            )

            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)

            return redirect('store:home')

        else:
            messages.error(
                request,
                'Invalid username or password. Please try again.'
            )

    else:
        form = AuthenticationForm(request)

        for field in form.fields.values():
            field.widget.attrs.update({
                'class': 'form-control'
            })

    next_url = (
        request.POST.get('next')
        or request.GET.get('next', '')
    )

    return render(request, 'store/login.html', {
        'form': form,
        'next': next_url,
    })


def logout_view(request):
    logout(request)

    messages.success(
        request,
        'You have been logged out successfully.'
    )

    return redirect('store:home')
