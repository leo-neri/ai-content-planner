from django import forms
from .models import Post

class PostCreationForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['date', 'content_type', 'sub_content_type', 'platform', 'short_description', 'copy']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'content_type': forms.Select(attrs={'class': 'form-select'}),
            'sub_content_type': forms.Select(attrs={'class': 'form-select'}),
            'platform': forms.Select(attrs={'class': 'form-select'}),
            'short_description': forms.TextInput(attrs={'class': 'form-control'}),
            'copy': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'date': 'Data',
            'content_type': 'Tipo de Conteúdo',
            'sub_content_type': 'Subtipo de Conteúdo',
            'platform': 'Plataforma',
            'short_description': 'Descrição Curta',
            'copy': 'Legenda do Post',
        }
