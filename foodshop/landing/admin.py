from django.contrib import admin
from .models import Order, OrderItem, CustomerReview


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('subtotal',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display  = ('id', 'user', 'status', 'total_price', 'created_at')
    list_filter   = ('status',)
    search_fields = ('user__username',)
    inlines       = [OrderItemInline]


@admin.register(CustomerReview)
class CustomerReviewAdmin(admin.ModelAdmin):
    list_display   = ('name', 'rating', 'dish', 'title', 'approved', 'created_at')
    list_filter    = ('approved', 'rating')
    search_fields  = ('name', 'dish', 'text')
    list_editable  = ('approved',)
    readonly_fields = ('created_at', 'user')
    actions        = ['approve_reviews', 'unapprove_reviews']

    @admin.action(description='✅ Approve selected reviews')
    def approve_reviews(self, request, queryset):
        queryset.update(approved=True)

    @admin.action(description='❌ Unapprove selected reviews')
    def unapprove_reviews(self, request, queryset):
        queryset.update(approved=False)
