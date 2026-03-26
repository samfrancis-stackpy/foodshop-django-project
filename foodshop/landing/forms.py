from django import forms
from .models import CustomerReview

DISH_CHOICES = [
    ('', '— Select a dish (optional) —'),
    # Burgers
    ('Truffle Smash Burger', 'Truffle Smash Burger'),
    ('Classic BBQ Stack', 'Classic BBQ Stack'),
    ('Spicy Jalapeño Burger', 'Spicy Jalapeño Burger'),
    ('Mushroom Swiss Burger', 'Mushroom Swiss Burger'),
    ('Double Gold Burger', 'Double Gold Burger'),
    ('Crispy Chicken Burger', 'Crispy Chicken Burger'),
    # Pizza
    ('Prosciutto Truffle Pizza', 'Prosciutto Truffle Pizza'),
    ('Margherita Classica', 'Margherita Classica'),
    ('Quattro Formaggi', 'Quattro Formaggi'),
    ('Spicy Nduja Pizza', 'Spicy Nduja Pizza'),
    ('BBQ Chicken Pizza', 'BBQ Chicken Pizza'),
    # Pasta
    ('Fettuccine al Tartufo', 'Fettuccine al Tartufo'),
    ('Penne Arrabbiata', 'Penne Arrabbiata'),
    ('Cacio e Pepe', 'Cacio e Pepe'),
    ('Tagliatelle Bolognese', 'Tagliatelle Bolognese'),
    # Desserts
    ('Lava Cake Royale', 'Lava Cake Royale'),
    ('Tiramisu Classico', 'Tiramisu Classico'),
    ('Crème Brûlée', 'Crème Brûlée'),
    ('Mango Panna Cotta', 'Mango Panna Cotta'),
    # Sushi
    ('Dragon Roll', 'Dragon Roll'),
    ('Salmon Nigiri (6 pcs)', 'Salmon Nigiri (6 pcs)'),
    ('Rainbow Roll', 'Rainbow Roll'),
    ('Spicy Tuna Roll', 'Spicy Tuna Roll'),
    ('Tempura Prawn Roll', 'Tempura Prawn Roll'),
    # Steaks
    ('Wagyu Ribeye', 'Wagyu Ribeye'),
    ('Signature Tenderloin', 'Signature Tenderloin'),
    ('NY Strip Steak', 'NY Strip Steak'),
    ('Bone-In Tomahawk', 'Bone-In Tomahawk'),
]


class CustomerReviewForm(forms.ModelForm):
    dish = forms.ChoiceField(choices=DISH_CHOICES, required=False, label='Dish You Tried')

    class Meta:
        model = CustomerReview
        fields = ['name', 'email', 'dish', 'rating', 'title', 'text']
        widgets = {
            'name':   forms.TextInput(attrs={'placeholder': 'Your full name'}),
            'email':  forms.EmailInput(attrs={'placeholder': 'your@email.com (private)'}),
            'rating': forms.RadioSelect(),
            'title':  forms.TextInput(attrs={'placeholder': 'e.g. Best burger in the city!'}),
            'text':   forms.Textarea(attrs={'placeholder': 'Share your experience — what you loved, what we can improve…', 'rows': 5}),
        }
        labels = {
            'name':   'Your Name',
            'email':  'Email Address',
            'rating': 'Your Rating',
            'title':  'Review Headline',
            'text':   'Your Review',
        }
