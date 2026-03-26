from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.http import JsonResponse
from .models import Order, OrderItem, CustomerReview
from .forms import CustomerReviewForm

# ── WhatsApp business number (replace with your real number) ──
WHATSAPP_NUMBER = '917904090165'


# ─────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────

def get_all_dishes():
    """Return a flat dict of dish data keyed by name (lowercase) for cart lookups."""
    return {
        # Burgers
        'truffle smash burger':    {'image': 'landing/images/hero_burger.png', 'price': 500},
        'classic bbq stack':       {'image': 'landing/images/hero_burger.png', 'price': 420},
        'spicy jalapeño burger':   {'image': 'landing/images/hero_burger.png', 'price': 460},
        'mushroom swiss burger':   {'image': 'landing/images/hero_burger.png', 'price': 445},
        'double gold burger':      {'image': 'landing/images/hero_burger.png', 'price': 580},
        'crispy chicken burger':   {'image': 'landing/images/hero_burger.png', 'price': 399},
        # Pizza
        'prosciutto truffle pizza':{'image': 'landing/images/pizza.png',       'price': 599},
        'margherita classica':     {'image': 'landing/images/pizza.png',       'price': 399},
        'quattro formaggi':        {'image': 'landing/images/pizza.png',       'price': 549},
        'spicy nduja pizza':       {'image': 'landing/images/pizza.png',       'price': 569},
        'bbq chicken pizza':       {'image': 'landing/images/pizza.png',       'price': 519},
        # Pasta
        'fettuccine al tartufo':   {'image': 'landing/images/pasta.png',       'price': 399},
        'penne arrabbiata':        {'image': 'landing/images/pasta.png',       'price': 299},
        'cacio e pepe':            {'image': 'landing/images/pasta.png',       'price': 349},
        'tagliatelle bolognese':   {'image': 'landing/images/pasta.png',       'price': 379},
        # Desserts
        'lava cake royale':        {'image': 'landing/images/dessert.png',     'price': 299},
        'tiramisu classico':       {'image': 'landing/images/dessert.png',     'price': 249},
        'crème brûlée':            {'image': 'landing/images/dessert.png',     'price': 279},
        'mango panna cotta':       {'image': 'landing/images/dessert.png',     'price': 229},
        # Sushi
        'dragon roll':             {'image': 'landing/images/sushi.png',       'price': 549},
        'salmon nigiri (6 pcs)':   {'image': 'landing/images/sushi.png',       'price': 449},
        'rainbow roll':            {'image': 'landing/images/sushi.png',       'price': 599},
        'spicy tuna roll':         {'image': 'landing/images/sushi.png',       'price': 479},
        'tempura prawn roll':      {'image': 'landing/images/sushi.png',       'price': 519},
        # Steaks
        'wagyu ribeye':            {'image': 'landing/images/steak.png',       'price': 1499},
        'signature tenderloin':    {'image': 'landing/images/steak.png',       'price': 999},
        'ny strip steak':          {'image': 'landing/images/steak.png',       'price': 849},
        'bone-in tomahawk':        {'image': 'landing/images/steak.png',       'price': 2199},
    }


def get_cart(request):
    return request.session.get('cart', [])


def save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


def cart_item_count(request):
    return sum(item['qty'] for item in get_cart(request))


# ─────────────────────────────────────────────────────────────
#  AUTH VIEWS
# ─────────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('landing:menu')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! 🎉 Your account is ready.')
            return redirect('landing:menu')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


# ─────────────────────────────────────────────────────────────
#  CONTACT VIEW
# ─────────────────────────────────────────────────────────────

@require_POST
def contact(request):
    """Receive the contact form from index.html and redirect back with a flag."""
    # In a real project you could email the submission here.
    # For now we just redirect with a query-param so the page shows the success banner.
    return redirect('/?sent=1#contact')

# ─────────────────────────────────────────────────────────────

def submit_review(request):
    cart_count    = cart_item_count(request) if request.user.is_authenticated else 0
    recent_reviews = CustomerReview.objects.filter(approved=True)[:4]

    if request.method == 'POST':
        form = CustomerReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            if request.user.is_authenticated:
                review.user = request.user
                if not review.name:
                    review.name = request.user.get_full_name() or request.user.username
            review.save()
            rating = review.rating
            return render(request, 'landing/review.html', {
                'form':           CustomerReviewForm(),
                'submitted':      True,
                'submitted_name': review.name,
                'submitted_dish': review.dish,
                'submitted_stars': range(rating),
                'submitted_empty': range(5 - rating),
                'cart_count':     cart_count,
                'recent_reviews': recent_reviews,
            })
    else:
        initial = {}
        if request.user.is_authenticated:
            initial['name'] = request.user.get_full_name() or request.user.username
            initial['email'] = request.user.email
        form = CustomerReviewForm(initial=initial)

    return render(request, 'landing/review.html', {
        'form':          form,
        'submitted':     False,
        'cart_count':    cart_count,
        'recent_reviews': recent_reviews,
    })

#  CART VIEWS
# ─────────────────────────────────────────────────────────────

@login_required
@require_POST
def add_to_cart(request):
    name  = request.POST.get('name', '').strip()
    price = request.POST.get('price', '0').replace('₹', '').strip()

    try:
        price = int(float(price))
    except ValueError:
        price = 0

    image = request.POST.get('image', '')
    cart  = get_cart(request)

    for item in cart:
        if item['name'].lower() == name.lower():
            item['qty'] += 1
            save_cart(request, cart)
            return JsonResponse({'status': 'updated', 'count': cart_item_count(request)})

    cart.append({'name': name, 'price': price, 'image': image, 'qty': 1})
    save_cart(request, cart)
    return JsonResponse({'status': 'added', 'count': cart_item_count(request)})


@login_required
def view_cart(request):
    cart = get_cart(request)
    total = sum(item['price'] * item['qty'] for item in cart)
    return render(request, 'landing/cart.html', {
        'cart': cart,
        'total': total,
        'cart_count': cart_item_count(request),
    })


@login_required
@require_POST
def remove_from_cart(request, index):
    cart = get_cart(request)
    if 0 <= index < len(cart):
        cart.pop(index)
        save_cart(request, cart)
    return redirect('landing:cart')


@login_required
@require_POST
def clear_cart(request):
    save_cart(request, [])
    return redirect('landing:cart')


# ─────────────────────────────────────────────────────────────
#  CHECKOUT & BILL
# ─────────────────────────────────────────────────────────────

@login_required
@require_POST
def checkout(request):
    cart = get_cart(request)
    if not cart:
        messages.warning(request, 'Your cart is empty!')
        return redirect('landing:cart')

    total = sum(Decimal(item['price']) * item['qty'] for item in cart)
    order = Order.objects.create(user=request.user, total_price=total)

    for item in cart:
        OrderItem.objects.create(
            order    = order,
            name     = item['name'],
            image    = item.get('image', ''),
            price    = Decimal(item['price']),
            quantity = item['qty'],
        )

    save_cart(request, [])   # clear cart after order
    return redirect('landing:order_bill', order_id=order.pk)


@login_required
def order_bill(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    items = order.items.all()

    # Build WhatsApp message
    lines = [f'🍽️ *SAMSUU CAFE — Order #{order.pk}*', '']
    for it in items:
        lines.append(f'• {it.quantity}× {it.name}  — ₹{it.price * it.quantity}')
    lines += ['', f'*Total: ₹{order.total_price}*', f'Customer: {request.user.get_full_name() or request.user.username}']
    wa_text = '%0A'.join(lines)
    wa_link = f'https://wa.me/{WHATSAPP_NUMBER}?text={wa_text}'

    return render(request, 'landing/bill.html', {
        'order':    order,
        'items':    items,
        'wa_link':  wa_link,
        'cart_count': 0,
    })


# ─────────────────────────────────────────────────────────────
#  LANDING PAGES
# ─────────────────────────────────────────────────────────────

def index(request):
    categories = [
        {'name': 'Burgers', 'icon': '🍔', 'count': '24 items', 'color': '#FF6B35'},
        {'name': 'Pizza',   'icon': '🍕', 'count': '18 items', 'color': '#E94560'},
        {'name': 'Pasta',   'icon': '🍝', 'count': '15 items', 'color': '#F5A623'},
        {'name': 'Desserts','icon': '🍰', 'count': '20 items', 'color': '#C678DD'},
        {'name': 'Sushi',   'icon': '🍱', 'count': '12 items', 'color': '#61AFEF'},
        {'name': 'Steaks',  'icon': '🥩', 'count': '10 items', 'color': '#E06C75'},
    ]

    featured_dishes = [
        {
            'name': 'Truffle Smash Burger',
            'description': 'Double smash patty with truffle aioli, aged cheddar & crispy onions',
            'price': '₹500.00', 'rating': '4.9',
            'image': 'landing/images/hero_burger.png', 'tag': 'Best Seller', 'tag_color': '#FF6B35',
        },
        {
            'name': 'Prosciutto Truffle Pizza',
            'description': 'Wood-fired crust, burrata, prosciutto crudo & black truffle shavings',
            'price': '₹599.00', 'rating': '4.8',
            'image': 'landing/images/pizza.png', 'tag': "Chef's Pick", 'tag_color': '#E94560',
        },
        {
            'name': 'Fettuccine al Tartufo',
            'description': 'Handmade fettuccine in truffle cream sauce with shaved 24-month parmesan',
            'price': '₹399.00', 'rating': '4.7',
            'image': 'landing/images/pasta.png', 'tag': 'New', 'tag_color': '#F5A623',
        },
        {
            'name': 'Lava Cake Royale',
            'description': 'Dark chocolate lava cake with vanilla gelato and fresh raspberry coulis',
            'price': '₹299.00', 'rating': '5.0',
            'image': 'landing/images/dessert.png', 'tag': '⭐ Top Rated', 'tag_color': '#C678DD',
        },
    ]

    reviews = [
        {
            'name': 'Messi.', 'avatar': 'LM', 'stars': 5,
            'text': 'Absolutely phenomenal experience! The truffle burger is life-changing.',
            'date': 'March 2026', 'color': '#FF6B35',
        },
        {
            'name': 'Ronaldo.', 'avatar': 'CR', 'stars': 5,
            'text': 'The finest pizza I\'ve ever had outside of Naples. Back every week!',
            'date': 'February 2026', 'color': '#E94560',
        },
        {
            'name': 'Neymar.', 'avatar': 'NJR', 'stars': 5,
            'text': 'The lava cake is pure magic. Every bite felt like a celebration.',
            'date': 'March 2026', 'color': '#C678DD',
        },
    ]

    cart_count = cart_item_count(request) if request.user.is_authenticated else 0
    db_reviews = CustomerReview.objects.filter(approved=True)[:6]

    return render(request, 'landing/index.html', {
        'categories':      categories,
        'featured_dishes': featured_dishes,
        'reviews':         reviews,
        'db_reviews':      db_reviews,
        'cart_count':      cart_count,
        'contact_sent':    request.GET.get('sent') == '1',
    })


def menu(request):
    cart_count = cart_item_count(request) if request.user.is_authenticated else 0

    categories = [
        {
            'name': 'Burgers', 'slug': 'burgers', 'icon': '🍔', 'count': '6 items', 'color': '#FF6B35',
            'dishes': [
                {'name': 'Truffle Smash Burger',  'description': 'Double smash patty with truffle aioli, aged cheddar & crispy onions on a brioche bun',        'price': '₹500', 'price_raw': '500', 'original_price': '₹599', 'rating': '4.9', 'image': 'landing/images/hero_burger.png', 'badge': 'Best Seller',  'badge_color': '#FF6B35', 'prep_time': '20 min'},
                {'name': 'Classic BBQ Stack',      'description': 'Beef patty, smoked bacon, BBQ sauce, pickles & crunchy lettuce',                              'price': '₹420', 'price_raw': '420', 'original_price': None,     'rating': '4.7', 'image': 'landing/images/hero_burger.png', 'badge': None,           'badge_color': None,      'prep_time': '18 min'},
                {'name': 'Spicy Jalapeño Burger',  'description': 'Fiery jalapeño relish, pepper jack cheese, chipotle mayo & crispy onion rings',               'price': '₹460', 'price_raw': '460', 'original_price': None,     'rating': '4.6', 'image': 'landing/images/hero_burger.png', 'badge': '🌶 Spicy',      'badge_color': '#C93A3A', 'prep_time': '20 min'},
                {'name': 'Mushroom Swiss Burger',  'description': 'Sautéed wild mushrooms, Swiss cheese, garlic aioli on sourdough bun',                        'price': '₹445', 'price_raw': '445', 'original_price': None,     'rating': '4.5', 'image': 'landing/images/hero_burger.png', 'badge': 'Veggie',        'badge_color': '#2D7A4F', 'prep_time': '17 min'},
                {'name': 'Double Gold Burger',     'description': 'Two premium beef patties, double cheddar, caramelised onions & secret sauce',                 'price': '₹580', 'price_raw': '580', 'original_price': None,     'rating': '4.8', 'image': 'landing/images/hero_burger.png', 'badge': 'New',           'badge_color': '#C9913A', 'prep_time': '25 min'},
                {'name': 'Crispy Chicken Burger',  'description': 'Southern-fried chicken breast, honey mustard, coleslaw & pickles',                           'price': '₹399', 'price_raw': '399', 'original_price': None,     'rating': '4.6', 'image': 'landing/images/hero_burger.png', 'badge': None,           'badge_color': None,      'prep_time': '22 min'},
            ],
        },
        {
            'name': 'Pizza', 'slug': 'pizza', 'icon': '🍕', 'count': '5 items', 'color': '#E94560',
            'dishes': [
                {'name': 'Prosciutto Truffle Pizza', 'description': 'Wood-fired crust, burrata, prosciutto crudo & black truffle shavings',               'price': '₹599', 'price_raw': '599', 'original_price': '₹699', 'rating': '4.8', 'image': 'landing/images/pizza.png', 'badge': "Chef's Pick",  'badge_color': '#E94560', 'prep_time': '25 min'},
                {'name': 'Margherita Classica',      'description': 'San Marzano tomatoes, fresh mozzarella di bufala & fragrant basil',                  'price': '₹399', 'price_raw': '399', 'original_price': None,     'rating': '4.7', 'image': 'landing/images/pizza.png', 'badge': 'Vegetarian',   'badge_color': '#2D7A4F', 'prep_time': '20 min'},
                {'name': 'Quattro Formaggi',         'description': 'Mozzarella, gorgonzola, parmesan, and taleggio on a thin golden crust',              'price': '₹549', 'price_raw': '549', 'original_price': None,     'rating': '4.6', 'image': 'landing/images/pizza.png', 'badge': None,           'badge_color': None,      'prep_time': '22 min'},
                {'name': 'Spicy Nduja Pizza',        'description': 'Nduja sausage, roasted peppers, honey chilli drizzle & fresh rocket',                'price': '₹569', 'price_raw': '569', 'original_price': None,     'rating': '4.7', 'image': 'landing/images/pizza.png', 'badge': '🌶 Hot',        'badge_color': '#C93A3A', 'prep_time': '24 min'},
                {'name': 'BBQ Chicken Pizza',        'description': 'Smoky BBQ base, grilled chicken, red onion, jalapeños & extra mozzarella',            'price': '₹519', 'price_raw': '519', 'original_price': None,     'rating': '4.5', 'image': 'landing/images/pizza.png', 'badge': 'Popular',      'badge_color': '#F5A623', 'prep_time': '25 min'},
            ],
        },
        {
            'name': 'Pasta', 'slug': 'pasta', 'icon': '🍝', 'count': '4 items', 'color': '#F5A623',
            'dishes': [
                {'name': 'Fettuccine al Tartufo',  'description': 'Handmade fettuccine in truffle cream sauce with shaved 24-month parmesan',             'price': '₹399', 'price_raw': '399', 'original_price': None, 'rating': '4.7', 'image': 'landing/images/pasta.png', 'badge': 'New',          'badge_color': '#F5A623', 'prep_time': '18 min'},
                {'name': 'Penne Arrabbiata',        'description': 'Classic spicy tomato sauce, garlic, red chilli flakes & fresh parsley',               'price': '₹299', 'price_raw': '299', 'original_price': None, 'rating': '4.5', 'image': 'landing/images/pasta.png', 'badge': 'Vegan',         'badge_color': '#2D7A4F', 'prep_time': '15 min'},
                {'name': 'Cacio e Pepe',            'description': 'Tonnarelli pasta, aged Pecorino Romano, black pepper — a Roman classic',              'price': '₹349', 'price_raw': '349', 'original_price': None, 'rating': '4.8', 'image': 'landing/images/pasta.png', 'badge': "Chef's Pick",  'badge_color': '#E94560', 'prep_time': '16 min'},
                {'name': 'Tagliatelle Bolognese',   'description': 'Slow-braised beef & pork ragù, handmade tagliatelle, rich tomato base',               'price': '₹379', 'price_raw': '379', 'original_price': None, 'rating': '4.6', 'image': 'landing/images/pasta.png', 'badge': 'Best Seller',  'badge_color': '#FF6B35', 'prep_time': '20 min'},
            ],
        },
        {
            'name': 'Desserts', 'slug': 'desserts', 'icon': '🍰', 'count': '4 items', 'color': '#C678DD',
            'dishes': [
                {'name': 'Lava Cake Royale',   'description': 'Dark chocolate lava cake with vanilla gelato and fresh raspberry coulis',        'price': '₹299', 'price_raw': '299', 'original_price': None, 'rating': '5.0', 'image': 'landing/images/dessert.png', 'badge': '⭐ Top Rated', 'badge_color': '#C678DD', 'prep_time': '12 min'},
                {'name': 'Tiramisu Classico',  'description': 'Espresso-soaked ladyfingers, mascarpone cream & dark cocoa dusting',            'price': '₹249', 'price_raw': '249', 'original_price': None, 'rating': '4.9', 'image': 'landing/images/dessert.png', 'badge': 'Signature',   'badge_color': '#C9913A', 'prep_time': '10 min'},
                {'name': 'Crème Brûlée',       'description': 'Silky vanilla custard with a perfectly caramelised golden sugar crust',        'price': '₹279', 'price_raw': '279', 'original_price': None, 'rating': '4.7', 'image': 'landing/images/dessert.png', 'badge': None,          'badge_color': None,      'prep_time': '14 min'},
                {'name': 'Mango Panna Cotta',  'description': 'Delicate Italian panna cotta with fresh Alphonso mango coulis & mint',         'price': '₹229', 'price_raw': '229', 'original_price': None, 'rating': '4.6', 'image': 'landing/images/dessert.png', 'badge': 'Seasonal',    'badge_color': '#F5A623', 'prep_time': '8 min'},
            ],
        },
        {
            'name': 'Sushi', 'slug': 'sushi', 'icon': '🍱', 'count': '5 items', 'color': '#61AFEF',
            'dishes': [
                {'name': 'Dragon Roll',          'description': 'Tempura shrimp, avocado, cucumber, topped with thinly sliced avocado & unagi sauce', 'price': '₹549', 'price_raw': '549', 'original_price': '₹649', 'rating': '4.9', 'image': 'landing/images/sushi.png', 'badge': 'Best Seller',  'badge_color': '#61AFEF', 'prep_time': '20 min'},
                {'name': 'Salmon Nigiri (6 pcs)','description': 'Premium Norwegian salmon over hand-shaped sushi rice with wasabi',                   'price': '₹449', 'price_raw': '449', 'original_price': None,     'rating': '4.8', 'image': 'landing/images/sushi.png', 'badge': "Chef's Pick",  'badge_color': '#E94560', 'prep_time': '15 min'},
                {'name': 'Rainbow Roll',         'description': 'California roll topped with salmon, tuna, yellowtail & avocado slices',              'price': '₹599', 'price_raw': '599', 'original_price': None,     'rating': '4.7', 'image': 'landing/images/sushi.png', 'badge': 'Popular',      'badge_color': '#C678DD', 'prep_time': '22 min'},
                {'name': 'Spicy Tuna Roll',      'description': 'Fresh tuna, spicy sriracha mayo, cucumber & toasted sesame seeds',                   'price': '₹479', 'price_raw': '479', 'original_price': None,     'rating': '4.6', 'image': 'landing/images/sushi.png', 'badge': '🌶 Spicy',      'badge_color': '#C93A3A', 'prep_time': '18 min'},
                {'name': 'Tempura Prawn Roll',   'description': 'Crispy tempura prawns, cream cheese, mango & chilli mayo',                          'price': '₹519', 'price_raw': '519', 'original_price': None,     'rating': '4.5', 'image': 'landing/images/sushi.png', 'badge': 'New',           'badge_color': '#F5A623', 'prep_time': '20 min'},
            ],
        },
        {
            'name': 'Steaks', 'slug': 'steaks', 'icon': '🥩', 'count': '4 items', 'color': '#E06C75',
            'dishes': [
                {'name': 'Wagyu Ribeye',         'description': 'A5 Wagyu ribeye, 200g, with truffle butter, crispy shallots & red wine jus',       'price': '₹1499', 'price_raw': '1499', 'original_price': '₹1799', 'rating': '5.0', 'image': 'landing/images/steak.png', 'badge': '⭐ Premium',  'badge_color': '#C9913A', 'prep_time': '30 min'},
                {'name': 'Signature Tenderloin', 'description': 'Grass-fed beef tenderloin, chimichurri sauce, garlic mash & seasonal greens',      'price': '₹999',  'price_raw': '999',  'original_price': None,      'rating': '4.9', 'image': 'landing/images/steak.png', 'badge': "Chef's Pick", 'badge_color': '#E94560', 'prep_time': '28 min'},
                {'name': 'NY Strip Steak',       'description': 'Prime NY strip, 250g, herb crust, grilled asparagus & peppercorn sauce',           'price': '₹849',  'price_raw': '849',  'original_price': None,      'rating': '4.7', 'image': 'landing/images/steak.png', 'badge': 'Best Seller', 'badge_color': '#E06C75', 'prep_time': '25 min'},
                {'name': 'Bone-In Tomahawk',     'description': '800g tomahawk, dry-aged 28 days, served with truffle fries & béarnaise',          'price': '₹2199', 'price_raw': '2199', 'original_price': None,      'rating': '4.8', 'image': 'landing/images/steak.png', 'badge': 'Signature',  'badge_color': '#C9913A', 'prep_time': '40 min'},
            ],
        },
    ]

    return render(request, 'landing/menu.html', {
        'categories': categories,
        'cart_count': cart_count,
    })
