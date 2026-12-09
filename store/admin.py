
from django.contrib import admin
from .models import (
    Book,
    CartItem,
    Order,
    OrderItem,
    BookSellRequest,
    ContactMessage,
)


# ==========================================
# 1. BOOK ADMIN
# ==========================================

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'author',
        'level',
        'program_or_grade',
        'condition',
        'price',
        'stock',
    )

    list_filter = (
        'level',
        'condition',
    )

    search_fields = (
        'title',
        'author',
        'isbn',
        'program_or_grade',
    )

    list_editable = (
        'price',
        'stock',
    )

    ordering = ('title',)


# ==========================================
# 2. ORDER ADMIN
# ==========================================

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'full_name',
        'payment_method',
        'payment_status',
        'order_status',
        'total_amount',
        'created_at',
    )

    list_filter = (
        'payment_method',
        'payment_status',
        'order_status',
    )

    list_editable = (
        'order_status',
    )

    search_fields = (
        'full_name',
        'phone',
        'user__username',
    )

    ordering = ('-created_at',)


# ==========================================
# 3. BOOK SELL REQUEST ADMIN
# ==========================================

@admin.register(BookSellRequest)
class BookSellRequestAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'user',
        'level',
        'program_or_grade',
        'condition',
        'asking_price',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'level',
    )

    search_fields = (
        'title',
        'author',
        'user__username',
        'program_or_grade',
    )

    ordering = ('-created_at',)


# ==========================================
# 4. CART ITEM ADMIN
# ==========================================

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'book',
        'quantity',
        'subtotal',
        'added_at',
    )

    search_fields = (
        'user__username',
        'book__title',
    )

    ordering = ('-added_at',)


# ==========================================
# 5. ORDER ITEM ADMIN
# ==========================================

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'order',
        'book',
        'quantity',
        'price_at_purchase',
        'subtotal',
    )

    search_fields = (
        'book__title',
        'order__full_name',
    )


# ==========================================
# 6. CONTACT MESSAGE ADMIN
# ==========================================

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'email',
        'subject',
        'created_at',
    )

    search_fields = (
        'name',
        'email',
        'subject',
        'message',
    )

    ordering = ('-created_at',)
