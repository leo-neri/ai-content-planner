from django.db import models
from companies.models import Company
from django.db import models
from companies.models import Company
from social.models import SocialMediaPlatform


class PostIdea(models.Model):
    CONTENT_TYPE_CHOICES = [
        ('engagement', 'Engajamento'),
        ('conversion', 'Conversão'),
        ('newsletter', 'Newsletter'),
        ('inspirational_quote', 'Frase Inspiradora'),
    ]

    SUB_CONTENT_TYPE_CHOICES = [
        ('article', 'Artigo'),
        ('news', 'Notícia'),
        ('newsletter', 'Newsletter'),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='post_ideas')
    date = models.DateField()
    content_type = models.CharField(max_length=50, choices=CONTENT_TYPE_CHOICES)
    sub_content_type = models.CharField(max_length=50, choices=SUB_CONTENT_TYPE_CHOICES, blank=True, null=True)
    platform = models.CharField(max_length=20, default='INSTAGRAM')
    short_description = models.CharField(max_length=50, help_text='Descrição curta com até 5 palavras')
    copy = models.TextField(help_text='Legenda prévia do post')

    # Novos campos para armazenar sugestões
    copys = models.JSONField(default=list, blank=True, help_text='Lista de sugestões de copys')
    images = models.JSONField(default=list, blank=True, help_text='Lista de sugestões de imagens (URLs)')
    image_keywords = models.JSONField(default=list, blank=True, help_text='Lista de palavras-chave para busca de imagens')

    def __str__(self):
        return f"{self.date} - {self.get_content_type_display()} - {self.short_description} para {self.company.name}"

    class Meta:
        verbose_name_plural = "Post Ideas"



class Post(models.Model):
    CONTENT_TYPE_CHOICES = [
        ('engagement', 'Engajamento'),
        ('conversion', 'Conversão'),
        ('newsletter', 'Newsletter'),
        ('inspirational_quote', 'Frase Inspiradora'),
    ]

    SUB_CONTENT_TYPE_CHOICES = [
        ('article', 'Artigo'),
        ('news', 'Notícia'),
        ('newsletter', 'Newsletter'),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='posts')
    date = models.DateField()
    content_type = models.CharField(max_length=50, choices=CONTENT_TYPE_CHOICES)
    sub_content_type = models.CharField(max_length=50, choices=SUB_CONTENT_TYPE_CHOICES, blank=True, null=True)
    platform = models.CharField(max_length=20, default='INSTAGRAM')
    short_description = models.CharField(max_length=50, help_text='Descrição curta com até 5 palavras')
    copy = models.TextField(help_text='Legenda prévia do post')

    def __str__(self):
        return f"{self.date} - {self.get_content_type_display()} - {self.short_description} para {self.company.name}"


