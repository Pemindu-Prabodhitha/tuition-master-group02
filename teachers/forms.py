from django import forms
from .models import TeacherProfile, Subject


class TeacherProfileForm(forms.ModelForm):
    subjects = forms.ModelMultipleChoiceField(
        queryset=Subject.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )

    class Meta:
        model = TeacherProfile
        fields = ['qualifications', 'bio', 'experience_years', 'city', 'hourly_rate_lkr', 'subjects']
        widgets = {
            'qualifications': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'B.Sc. Special, University of Kelaniya'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 60}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'hourly_rate_lkr': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 50000}),
        }

    def clean_qualifications(self):
        qualifications = self.cleaned_data.get('qualifications', '').strip()
        if len(qualifications) < 3:
            raise forms.ValidationError("Please provide your academic qualifications (at least 3 characters).")
        return qualifications

    def clean_bio(self):
        bio = self.cleaned_data.get('bio', '').strip()
        if len(bio) < 15:
            raise forms.ValidationError("Please write a brief bio (at least 15 characters) for prospective students.")
        return bio

    def clean_experience_years(self):
        years = self.cleaned_data.get('experience_years')
        if years is not None and years > 60:
            raise forms.ValidationError("Experience years cannot exceed 60.")
        return years

    def clean_hourly_rate_lkr(self):
        rate = self.cleaned_data.get('hourly_rate_lkr')
        if rate is not None and rate > 50000:
            raise forms.ValidationError("Hourly rate cannot exceed LKR 50,000.")
        return rate
