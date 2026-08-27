from django.db import models
from django.utils.text import slugify

# Create your models here.

class Products(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Chegirma foizi (0-100)")
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    category = models.CharField(max_length=50, default='Boshqa')
    created_at = models.DateField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def discounted_price(self):
        if self.discount_percent > 0:
            return self.price - (self.price * self.discount_percent / 100)
        return self.price

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-created_at']

class Usermodel(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('admin', 'Admin'),
    ]
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)

    password = models.CharField(max_length=100)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    email_confirm_code = models.CharField(max_length=6, blank=True, null=True)
    email_confirm_code_expires = models.DateTimeField(blank=True, null=True)
