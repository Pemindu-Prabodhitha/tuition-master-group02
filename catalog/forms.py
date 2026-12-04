from django import forms


class ContactForm(forms.Form):
    """Public contact form for student and tutor inquiries."""
    name = forms.CharField(
        max_length=100,
        min_length=2,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your full name'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'})
    )
    subject = forms.CharField(
        max_length=150,
        min_length=3,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'How can we help?'})
    )
    message = forms.CharField(
        min_length=10,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Write your message here...'})
    )
