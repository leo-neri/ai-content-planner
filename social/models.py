from django.db import models

class SocialMediaPlatform(models.Model):
    PLATFORM_CHOICES = [
        ('INSTAGRAM', 'Instagram'),
        ('FACEBOOK', 'Facebook'),
        ('TWITTER', 'Twitter'),
        ('LINKEDIN', 'LinkedIn'),
        ('TIKTOK', 'TikTok'),
        ('PINTEREST', 'Pinterest'),
        ('YOUTUBE', 'YouTube'),
        ('OTHER', 'Outro'),
    ]

    name = models.CharField(max_length=20, choices=PLATFORM_CHOICES, unique=True)
    url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.get_name_display()
