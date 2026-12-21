from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from social.models import SocialMediaPlatform  # Importação correta do app 'social'

class Company(models.Model):
    SECTOR_CHOICES = [
        ('TECH', 'Tecnologia'),
        ('HEALTH', 'Saúde'),
        ('EDU', 'Educação'),
        ('RETAIL', 'Varejo'),
        ('SERVICE', 'Serviços'),
        ('OTHER', 'Outro'),
    ]

    SIZE_CHOICES = [
        ('MICRO', '1-10 funcionários'),
        ('SMALL', '11-50 funcionários'),
        ('MEDIUM', '51-200 funcionários'),
        ('LARGE', '201+ funcionários'),
    ]

    BRAND_VOICE_CHOICES = [
        (1, 'Muito Formal'),
        (2, 'Formal'),
        (3, 'Neutro'),
        (4, 'Informal'),
        (5, 'Muito Informal'),
    ]

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='company')
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    sector = models.CharField(max_length=10, choices=SECTOR_CHOICES)
    size = models.CharField(max_length=10, choices=SIZE_CHOICES)
    mission = models.TextField()
    vision = models.TextField(blank=True, null=True)
    values = models.TextField(blank=True, null=True)
    main_products_services = models.TextField()
    target_audience = models.CharField(max_length=100)
    target_age_min = models.PositiveIntegerField()
    target_age_max = models.PositiveIntegerField()
    social_media_accounts = models.ManyToManyField(
        SocialMediaPlatform,
        through='CompanySocialMediaAccount',
        blank=True
    )
    primary_color = models.CharField(
        max_length=7,
        validators=[RegexValidator(r'^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$', 'Digite um código hexadecimal de cor válido.')]
    )
    secondary_color = models.CharField(
        max_length=7,
        validators=[RegexValidator(r'^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$', 'Digite um código hexadecimal de cor válido.')]
    )
    brand_message = models.TextField()
    brand_voice = models.IntegerField(choices=BRAND_VOICE_CHOICES)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    founded_year = models.PositiveIntegerField(blank=True, null=True)
    additional_info = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Empresas"

class CompanySocialMediaAccount(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='social_media_accounts_assoc')
    platform = models.ForeignKey(SocialMediaPlatform, on_delete=models.CASCADE, related_name='company_accounts')
    handle = models.CharField(max_length=100)
    followers = models.PositiveIntegerField(blank=True, null=True)
    profile_url = models.URLField(blank=True, null=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('company', 'platform')

    def __str__(self):
        return f"{self.company.name} no {self.platform.get_name_display()}"
