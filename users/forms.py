# users/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User, HealthProfile, StudentProfile

class CustomUserCreationForm(UserCreationForm):
    user_type = forms.ChoiceField(
        choices=User.USER_TYPE_CHOICES,
        initial='student', # Default to student for signup
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    university = forms.CharField(max_length=100, required=True, 
                                 widget=forms.TextInput(attrs={'class': 'form-control'}))
    
    # Health profile fields (make optional initially)
    has_peptic_ulcer = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))
    has_diabetes = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))
    is_lactose_intolerant = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))
    other_conditions = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2}))
    allergies = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2}))

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + (
            'user_type', 'opay_account_id', # OPay ID could be optional/added later
            'university',
            'has_peptic_ulcer', 'has_diabetes', 'is_lactose_intolerant',
            'other_conditions', 'allergies'
        )
        widgets = {
            'opay_account_id': forms.TextInput(attrs={'class': 'form-control'}),
        }


    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = self.cleaned_data["user_type"]
        
        # Placeholder for OPay ID during signup - can be required later
        opay_id = self.cleaned_data.get("opay_account_id")
        if opay_id:
            user.opay_account_id = opay_id

        if commit:
            user.save()
            # Create StudentProfile
            StudentProfile.objects.create(
                user=user,
                university=self.cleaned_data["university"]
            )
            # Create HealthProfile
            HealthProfile.objects.create(
                user=user,
                has_peptic_ulcer=self.cleaned_data["has_peptic_ulcer"],
                has_diabetes=self.cleaned_data["has_diabetes"],
                is_lactose_intolerant=self.cleaned_data["is_lactose_intolerant"],
                other_conditions=self.cleaned_data["other_conditions"],
                allergies=self.cleaned_data["allergies"]
            )
        return user

# You might also need a form for editing user profiles later
class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = '__all__'

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'opay_account_id'] # Exclude user_type from direct edit

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control'})
        # Make OPay Account ID optional here, or conditionally visible
        self.fields['opay_account_id'].required = False


class HealthProfileForm(forms.ModelForm):
    class Meta:
        model = HealthProfile
        exclude = ['user'] # User is set in the view

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'form-check-input'})
            else:
                field.widget.attrs.update({'class': 'form-control'})

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        exclude = ['user'] # User is set in the view

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs.update({'class': 'form-control'})