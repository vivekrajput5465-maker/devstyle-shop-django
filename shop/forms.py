from django import forms


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=120, label='Full name')
    phone = forms.RegexField(regex=r'^[0-9+() -]{7,20}$', label='Phone number')
    address = forms.CharField(max_length=500, widget=forms.Textarea(attrs={'rows': 4}), label='Delivery address')
