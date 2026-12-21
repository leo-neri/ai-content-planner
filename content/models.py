from django.db import models
from companies.models import Company
from social.models import SocialMediaPlatform

class ContentGoal(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class ContentPillar(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    priority = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['priority']
        verbose_name_plural = "Pilares de Conteúdo"

class ContentStrategy(models.Model):
    POSTING_FREQUENCY_CHOICES = [
        ('DAILY', 'Diariamente'),
        ('WEEKLY', 'Semanalmente'),
        ('BIWEEKLY', 'A cada duas semanas'),
        ('MONTHLY', 'Mensalmente'),
    ]

    DURATION_CHOICES = [
        ('QUARTERLY', 'Trimestral'),
        ('SEMIANNUAL', 'Semestral'),
        ('ANNUAL', 'Anual'),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='content_strategies')
    content_goals = models.ManyToManyField(ContentGoal, related_name='content_strategies')
    content_pillars = models.ManyToManyField(ContentPillar, blank=True, related_name='content_strategies')
    posting_frequency = models.CharField(max_length=10, choices=POSTING_FREQUENCY_CHOICES)
    platforms = models.ManyToManyField(SocialMediaPlatform, related_name='content_strategies')
    main_challenges = models.JSONField(default=list)
    seasonal_events = models.JSONField(blank=True, null=True)
    hashtags = models.TextField(blank=True, null=True)
    campaigns = models.TextField(blank=True, null=True)
    duration = models.CharField(max_length=20, choices=DURATION_CHOICES, default='QUARTERLY')
    additional_notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Estratégia de Conteúdo para {self.company.name}"

    class Meta:
        verbose_name_plural = "Estratégias de Conteúdo"
