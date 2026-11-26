from django.db import models
from django.utils.text import slugify

class KnowledgeArticle(models.Model):
    CATEGORY_CHOICES = [
        ('soil_health', 'Soil & Nutrient Management'),
        ('crop_selection', 'Crop Selection & Rotation'),
        ('pest_disease', 'Pest & Disease Control'),
        ('irrigation', 'Smart Irrigation & Water Saving'),
        ('organic', 'Organic & Regenerative Farming'),
        ('technology', 'AgTech & Precision Agriculture'),
    ]

    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=260, unique=True, blank=True)
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES, default='soil_health')
    summary = models.TextField(help_text='Brief teaser paragraph for card display')
    content = models.TextField(help_text='Detailed article content with formatting or markdown')
    author_name = models.CharField(max_length=100, default='Agronomy Advisory Board')
    read_time_minutes = models.PositiveIntegerField(default=5)
    image_url = models.URLField(blank=True, default='', help_text='Banner image URL')
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Agricultural Knowledge Article'
        verbose_name_plural = 'Agricultural Knowledge Articles'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while KnowledgeArticle.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
