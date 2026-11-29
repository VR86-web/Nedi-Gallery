from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils import timezone
from django.urls import reverse
from django.utils.text import slugify

class Blog(models.Model):
    title = models.CharField(
        max_length=200
        )
    
    slug = models.SlugField(
        blank=True,
        max_length=200,
        unique_for_date='published',
        )
    
    picture = models.ImageField(
        upload_to='blog_pictures/'
        )
    
    content = models.TextField(
        blank=True,
        help_text='Optional when you upload a PDF article.',
    )

    pdf_file = models.FileField(
        upload_to='blog_documents/',
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
        help_text='Optional PDF to convert into article text and images.',
    )

    pdf_html = models.TextField(
        blank=True,
        editable=False,
    )

    published = models.DateTimeField(
        default=timezone.now
        )

    created_at = models.DateTimeField(
        auto_now_add=True
        )
    
    updated_at = models.DateTimeField(
        auto_now=True
        )

    class Meta:
        ordering = ['-published']
        indexes = [
            models.Index(fields=['-published']),
        ]

    def get_absolute_url(self):
        return reverse(
            'blog:blog-detail',
            args=[
                self.published.year,
                self.published.month,
                self.published.day,
                self.slug,
            ]
        )

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)

        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title
