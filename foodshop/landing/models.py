from django.db import models
from django.contrib.auth.models import User


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending',   'Pending'),
        ('confirmed', 'Confirmed'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    user        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    created_at  = models.DateTimeField(auto_now_add=True)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    note        = models.TextField(blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Order #{self.pk} — {self.user.username} ({self.status})'


class OrderItem(models.Model):
    order    = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    name     = models.CharField(max_length=200)
    image    = models.CharField(max_length=300, blank=True)
    price    = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return f'{self.quantity}× {self.name}'


class CustomerReview(models.Model):
    RATING_CHOICES = [(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)]

    user        = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviews')
    name        = models.CharField(max_length=100)
    email       = models.EmailField(blank=True)
    dish        = models.CharField(max_length=200, blank=True, help_text='Which dish did you try?')
    rating      = models.PositiveSmallIntegerField(choices=RATING_CHOICES, default=5)
    title       = models.CharField(max_length=150, blank=True, help_text='One-line summary')
    text        = models.TextField(help_text='Tell us about your experience')
    approved    = models.BooleanField(default=False, help_text='Show this review on the homepage')
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.rating}★) — {self.created_at.strftime("%d %b %Y")}'

    def star_range(self):
        return range(self.rating)

    def empty_star_range(self):
        return range(5 - self.rating)
