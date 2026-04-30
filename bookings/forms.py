from django import forms
from django.utils import timezone
from .models import Booking, Review

class BookingRequestForm(forms.ModelForm):
    start_time = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        help_text="Select your preferred start time."
    )
    end_time = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        help_text="Select the expected end time."
    )
    
    class Meta:
        model = Booking
        fields = ['start_time', 'end_time', 'location', 'urgency_tag', 'waitlist']
        widgets = {
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full address or zoom link'}),
            'urgency_tag': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'waitlist': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_time')
        end = cleaned_data.get('end_time')
        
        if start and start < timezone.now():
            self.add_error('start_time', "Start time cannot be in the past.")
        
        if start and end and start >= end:
            self.add_error('end_time', "End time must be after start time.")
            
        return cleaned_data

class BookingStatusForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'})
        }

class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = ['rating', 'text']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-control'}),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Share your experience...'}),
        }
