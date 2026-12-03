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
            'qualifications': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'B.Sc. Special, University of Kelaniya',
            }),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'hourly_rate_lkr': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }
