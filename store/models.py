from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=20, default='🥊')

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=220)
    slug = models.SlugField(max_length=240, unique=True)
    price = models.PositiveIntegerField(default=0)
    original_price = models.PositiveIntegerField(null=True, blank=True)
    stock = models.PositiveIntegerField(default=20)
    sold_count = models.PositiveIntegerField(default=0)
    is_flash_sale = models.BooleanField(default=False)
    badge = models.CharField(max_length=40, default='UFC Official')
    image_url = models.URLField(max_length=500, blank=True)
    image = models.ImageField(upload_to='products/', null=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def discount_percent(self):
        if self.original_price and self.original_price > self.price:
            return round((1 - (self.price / self.original_price)) * 100)
        return 0

    @property
    def display_image(self):
        if self.image:
            return self.image.url
        return self.image_url or 'https://images.unsplash.com/photo-1549719386-74dfcbf7dbed?auto=format&fit=crop&w=600&q=80'

    def __str__(self):
        return self.name


class ProductReview(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    reviewer_name = models.CharField(max_length=100, default='Võ sĩ ẩn danh')
    rating = models.PositiveSmallIntegerField(default=5)
    variant_info = models.CharField(max_length=120, blank=True, default='Phân loại: Tiêu chuẩn')
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reviewer_name} - {self.product.name} ({self.rating}★)"
