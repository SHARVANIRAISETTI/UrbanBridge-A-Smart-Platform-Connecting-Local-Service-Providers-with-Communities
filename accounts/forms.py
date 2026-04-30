from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, ArtisanProfile, PortfolioImage

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'role')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Exclude Admin role from registration
        self.fields['role'].choices = [
            (role.value, role.label) for role in User.Role 
            if role != User.Role.ADMIN
        ]
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

class ArtisanProfileForm(forms.ModelForm):
    class Meta:
        model = ArtisanProfile
        fields = ['profile_picture', 'location_address', 'base_rate', 'dynamic_pricing']
        widgets = {
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
            'location_address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your full address'}),
            'base_rate': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'dynamic_pricing': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class PortfolioImageForm(forms.ModelForm):
    class Meta:
        model = PortfolioImage
        fields = ['image', 'caption']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'caption': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Describe this image'}),
        }
