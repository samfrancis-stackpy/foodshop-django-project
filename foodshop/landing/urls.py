from django.urls import path
from . import views

app_name = 'landing'

urlpatterns = [
    # ── Pages ──────────────────────────────────────────────
    path('',        views.index, name='index'),
    path('menu/',   views.menu,  name='menu'),

    # ── Cart ───────────────────────────────────────────────
    path('cart/',                    views.view_cart,       name='cart'),
    path('cart/add/',                views.add_to_cart,     name='add_to_cart'),
    path('cart/remove/<int:index>/', views.remove_from_cart,name='remove_from_cart'),
    path('cart/clear/',              views.clear_cart,      name='clear_cart'),

    # ── Checkout & Bill ─────────────────────────────────────
    path('checkout/',               views.checkout,    name='checkout'),
    path('order/<int:order_id>/',   views.order_bill,  name='order_bill'),

    # ── Auth extras ─────────────────────────────────────────
    path('accounts/register/', views.register_view, name='register'),

    # ── Reviews ──────────────────────────────────────────────
    path('review/', views.submit_review, name='submit_review'),

    # ── Contact ──────────────────────────────────────────────
    path('contact/', views.contact, name='contact'),
]
