from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    SOIL_CHOICES = [
        ('alluvial', 'Alluvial Soil (Loamy & Fertile)'),
        ('black', 'Black / Regur Soil (Clayey & Moisture-Retentive)'),
        ('red', 'Red and Yellow Soil (Slightly Acidic)'),
        ('laterite', 'Laterite Soil (Rich in Iron and Aluminium)'),
        ('sandy', 'Sandy / Arid Soil (High Drainage)'),
        ('clay_loam', 'Clayey Loam (Balanced Organic Matter)'),
        ('peaty', 'Peaty / Marshy Soil (High Organic Content)'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=20, blank=True, default='')
    farm_location = models.CharField(max_length=150, blank=True, default='', help_text='District, State, or Region')
    farm_size_acres = models.DecimalField(max_digits=6, decimal_places=2, default=2.5, help_text='Total farmland size in acres')
    primary_soil_type = models.CharField(max_length=40, choices=SOIL_CHOICES, default='alluvial')
    experience_years = models.PositiveIntegerField(default=3, help_text='Years of agricultural experience')
    bio = models.TextField(blank=True, default='', help_text='Short notes about crops grown or farm goals')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}'s Profile"

@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()
