from django import forms
from django.contrib.auth.models import User
from .models import Order, UserProfile

class UserRegisterForm(forms.ModelForm):
    email = forms.EmailField(required=True)
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': '••••••••'}), required=True)
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': '••••••••'}), required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data


class CheckoutForm(forms.ModelForm):
    card_number = forms.CharField(max_length=19, required=True, widget=forms.TextInput(attrs={'placeholder': '4532 •••• •••• 8912'}))
    card_expiry = forms.CharField(max_length=5, required=True, widget=forms.TextInput(attrs={'placeholder': '12/28'}))
    card_cvv = forms.CharField(max_length=4, required=True, widget=forms.TextInput(attrs={'placeholder': '382'}))

    class Meta:
        model = Order
        fields = ['full_name', 'email', 'phone', 'address', 'city', 'zip_code', 'payment_method']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Jane Doe'}),
            'email': forms.EmailInput(attrs={'placeholder': 'jane@example.com'}),
            'phone': forms.TextInput(attrs={'placeholder': '+1 (555) 019-2834'}),
            'address': forms.Textarea(attrs={'rows': 3, 'placeholder': '123 Tech Avenue, Suite 400'}),
            'city': forms.TextInput(attrs={'placeholder': 'San Francisco'}),
            'zip_code': forms.TextInput(attrs={'placeholder': '94107'}),
        }


class UserProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=50, required=False)
    last_name = forms.CharField(max_length=50, required=False)
    email = forms.EmailField(required=False)

    class Meta:
        model = UserProfile
        fields = ['phone', 'address', 'city', 'zip_code']
