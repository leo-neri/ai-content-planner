# # companies/signals.py
#
# from django.db.models.signals import post_save
# from django.dispatch import receiver
#
# from services.models import ContentCalendar
# from .models import Company
#
# @receiver(post_save, sender=Company)
# def create_content_calendar(sender, instance, created, **kwargs):
#     if created:
#         ContentCalendar.objects.create(
#             company=instance,
#             week_start_date=None,  # Inicialmente sem datas
#             week_end_date=None,
#             content_items=[]
#         )
