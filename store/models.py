from django.db import models

# Create your models here.
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


# ==========================================
# CHOICES
# ==========================================

class BookLevel(models.TextChoices):
    PLUS_TWO = 'PLUS_TWO', '+2'
    BACHELOR = 'BACHELOR', "Bachelor's"
    GENERAL = 'GENERAL', 'General'


class BookCondition(models.TextChoices):
    NEW = 'NEW', 'New'
    USED_LIKE_NEW = 'USED_LIKE_NEW', 'Used - Like New'
    USED_GOOD = 'USED_GOOD', 'Used - Good'


class SellBookCondition(models.TextChoices):
    USED_LIKE_NEW = 'USED_LIKE_NEW', 'Used - Like New'
    USED_GOOD = 'USED_GOOD', 'Used - Good'


class PaymentMethod(models.TextChoices):
    COD = 'COD', 'Cash on Delivery'
    KHALTI = 'KHALTI', 'Khalti'


class PaymentStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    PAID = 'PAID', 'Paid'
    FAILED = 'FAILED', 'Failed'


class OrderStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    CONFIRMED = 'CONFIRMED', 'Confirmed'
    SHIPPED = 'SHIPPED', 'Shipped'
    DELIVERED = 'DELIVERED', 'Delivered'
    CANCELLED = 'CANCELLED', 'Cancelled'


class SellRequestStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    APPROVED = 'APPROVED', 'Approved'
    REJECTED = 'REJECTED', 'Rejected'


# ==========================================
# 1. BOOK MODEL
# ==========================================

class Book(models.Model):

    title = models.CharField(max_length=255)

    author = models.CharField(max_length=255)

    isbn = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    level = models.CharField(
        max_length=20,
        choices=BookLevel.choices
    )

    program_or_grade = models.CharField(
        max_length=150,
        blank=True,
        default=''
    )

    condition = models.CharField(
        max_length=20,
        choices=BookCondition.choices
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )

    original_mrp = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )

    stock = models.PositiveIntegerField(default=0)

    description = models.TextField(blank=True)

    cover_image = models.ImageField(
        upload_to='books/'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def discount_percentage(self):
        if not self.original_mrp or self.original_mrp <= 0:
            return Decimal('0.00')

        discount = (
            (self.original_mrp - self.price)
            / self.original_mrp
        ) * Decimal('100')

        return max(
            discount,
            Decimal('0.00')
        ).quantize(Decimal('0.01'))

    def __str__(self):
        return f"{self.title} by {self.author}"

    class Meta:
        ordering = ['-created_at']

        verbose_name = 'Book'
        verbose_name_plural = 'Books'


# ==========================================
# 2. CART ITEM MODEL
# ==========================================

class CartItem(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cart_items'
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='cart_items'
    )

    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    added_at = models.DateTimeField(auto_now_add=True)

    @property
    def subtotal(self):
        return self.book.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.book.title}"

    class Meta:
        ordering = ['-added_at']

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'book'],
                name='unique_book_per_user_cart'
            )
        ]


# ==========================================
# 3. ORDER MODEL
# ==========================================

class Order(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders'
    )

    full_name = models.CharField(max_length=150)

    phone = models.CharField(max_length=20)

    delivery_address = models.TextField()

    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )

    pidx = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    order_status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING
    )

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.pk} - {self.user}"

    class Meta:
        ordering = ['-created_at']


# ==========================================
# 4. ORDER ITEM MODEL
# ==========================================

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name='order_items'
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    price_at_purchase = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )

    @property
    def subtotal(self):
        return self.price_at_purchase * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.book.title}"


# ==========================================
# 5. BOOK SELL REQUEST MODEL
# ==========================================

class BookSellRequest(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='book_sell_requests'
    )

    title = models.CharField(max_length=255)

    author = models.CharField(max_length=255)

    level = models.CharField(
        max_length=20,
        choices=BookLevel.choices
    )

    program_or_grade = models.CharField(
        max_length=150,
        blank=True,
        default=''
    )

    condition = models.CharField(
        max_length=20,
        choices=SellBookCondition.choices
    )

    asking_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )

    book_image = models.ImageField(
        upload_to='sell_requests/'
    )

    status = models.CharField(
        max_length=20,
        choices=SellRequestStatus.choices,
        default=SellRequestStatus.PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.status}"

    class Meta:
        ordering = ['-created_at']


# ==========================================
# 6. CONTACT MESSAGE MODEL
# ==========================================

class ContactMessage(models.Model):

    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=255)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject} - {self.name}"

    class Meta:
        ordering = ['-created_at']