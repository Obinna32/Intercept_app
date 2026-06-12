# bulk_buys/forms.py
from django import forms
from .models import BulkBuyPool, BulkProduct, PoolContribution

class BulkPoolCreateForm(forms.ModelForm):
    # We'll make the product a dropdown choice
    product = forms.ModelChoiceField(
        queryset=BulkProduct.objects.all(),
        empty_label="Select a Product",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    # Add a custom field for quantity to ensure it's positive
    target_quantity = forms.DecimalField(
        min_value=0.01, # Must be a positive quantity
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'})
    )
    
    class Meta:
        model = BulkBuyPool
        fields = ['product', 'target_quantity', 'delivery_location']
        widgets = {
            'delivery_location': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'product': 'What do you want to buy?',
            'target_quantity': 'How much do you need (in units)?',
            'delivery_location': 'Where should it be delivered on campus?',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # You can customize queryset for products if needed, e.g., only active products
        # self.fields['product'].queryset = BulkProduct.objects.filter(is_active=True)
        for field_name, field in self.fields.items():
            if field_name != 'product': # product widget already has class
                field.widget.attrs.update({'class': 'form-control'})

        product = forms.ModelChoiceField(
        queryset=BulkProduct.objects.all(),
        empty_label="Select a Product",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    target_quantity = forms.DecimalField(
        min_value=0.01,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'})
    )
    class Meta:
        model = BulkBuyPool
        fields = ['product', 'target_quantity', 'delivery_location']
        widgets = {
            'delivery_location': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'product': 'What do you want to buy?',
            'target_quantity': 'How much do you need (in units)?',
            'delivery_location': 'Where should it be delivered on campus?',
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name != 'product':
                field.widget.attrs.update({'class': 'form-control'})

# ADD THIS NEW FORM FOR CONTRIBUTIONS
class PoolContributionForm(forms.Form):
    quantity_to_contribute = forms.DecimalField(
        min_value=0.01,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        label="Quantity to contribute"
    )
    # We could add an OPay payment method choice here later

    def clean_quantity_to_contribute(self):
        quantity = self.cleaned_data['quantity_to_contribute']
        if quantity <= 0:
            raise forms.ValidationError("Quantity must be positive.")
        return quantity
