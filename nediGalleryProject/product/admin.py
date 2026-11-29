from django.contrib import admin
from django.contrib.admin import ModelAdmin
from django.db.models import Count

from nediGalleryProject.product.models import (
    Category,
    Collection,
    Product,
    ProductImage,
)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    list_display = ('name', 'gallery_image_count', 'price', 'category', 'short_description', 'description', 'collection',
                    'created_at', 'updated_at',)
    inlines = [ProductImageInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _gallery_image_count=Count('gallery_images')
        )

    @admin.display(description='Images')
    def gallery_image_count(self, product):
        return product._gallery_image_count


@admin.register(Collection)
class CollectionAdmin(ModelAdmin):
    list_display = ('name', 'description', 'collection_name_description', 'picture',)


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ('name', 'description', 'category_picture')

