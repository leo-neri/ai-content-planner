# generator/forms.py

from django import forms
from django.forms import CheckboxSelectMultiple
from content.models import ContentGoal

class PostGenerationForm(forms.Form):
    # Campos de Informação da Empresa (Somente Leitura)
    company_name = forms.CharField(
        max_length=100,
        required=False,
        disabled=True,
        label="Nome da Empresa",
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    company_description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        required=False,
        disabled=True,
        label="Descrição da Empresa"
    )
    primary_color = forms.CharField(
        max_length=7,
        required=False,
        disabled=True,
        label="Cor Primária",
        widget=forms.TextInput(attrs={'type': 'color', 'class': 'form-control form-control-color w-100'})
    )
    secondary_color = forms.CharField(
        max_length=7,
        required=False,
        disabled=True,
        label="Cor Secundária",
        widget=forms.TextInput(attrs={'type': 'color', 'class': 'form-control form-control-color w-100'})
    )
    brand_message = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        required=False,
        disabled=True,
        label="Mensagem da Marca"
    )

    # Campos de Estratégia de Conteúdo (Somente Leitura)
    posting_frequency = forms.ChoiceField(
        choices=[],
        required=False,
        disabled=True,
        label="Frequência de Postagem",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    content_goals = forms.MultipleChoiceField(
        choices=[],  # Serão definidos dinamicamente na view
        required=False,
        widget=CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        disabled=True,
        label="Metas de Conteúdo"
    )
    main_challenges = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        required=False,
        disabled=True,
        label="Principais Desafios"
    )

    # Campos para Geração de Post
    social_media = forms.ChoiceField(
        choices=[],  # Serão definidos dinamicamente na view
        required=True,
        label="Plataforma de Mídia Social",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    post_type = forms.ChoiceField(
        choices=[('image', 'Imagem'), ('carousel', 'Carrossel')],
        required=True,
        label="Tipo de Post",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    custom_description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        required=False,
        label="Descrição Personalizada do Post",
        help_text="Personalize a descrição para este post."
    )

    def __init__(self, *args, **kwargs):
        content_goals_choices = kwargs.pop('content_goals_choices', [])
        social_media_choices = kwargs.pop('social_media_choices', [])
        posting_frequency_choices = kwargs.pop('posting_frequency_choices', [])
        super(PostGenerationForm, self).__init__(*args, **kwargs)
        self.fields['content_goals'].choices = content_goals_choices
        self.fields['social_media'].choices = social_media_choices
        self.fields['posting_frequency'].choices = posting_frequency_choices
