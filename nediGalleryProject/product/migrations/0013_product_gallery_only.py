from django.db import migrations


def move_product_pictures_to_gallery(apps, schema_editor):
    Product = apps.get_model('product', 'Product')
    ProductImage = apps.get_model('product', 'ProductImage')
    database = schema_editor.connection.alias

    products = Product.objects.using(database).exclude(picture='').iterator()
    for product in products:
        ProductImage.objects.using(database).create(
            product_id=product.pk,
            image=product.picture,
        )


def restore_first_gallery_image(apps, schema_editor):
    Product = apps.get_model('product', 'Product')
    ProductImage = apps.get_model('product', 'ProductImage')
    database = schema_editor.connection.alias
    restored_products = set()

    images = ProductImage.objects.using(database).order_by(
        'product_id', 'id'
    ).iterator()
    for image in images:
        if image.product_id in restored_products:
            continue
        Product.objects.using(database).filter(pk=image.product_id).update(
            picture=image.image
        )
        restored_products.add(image.product_id)


class Migration(migrations.Migration):

    dependencies = [
        ('product', '0012_productimage'),
    ]

    operations = [
        migrations.RunPython(
            move_product_pictures_to_gallery,
            restore_first_gallery_image,
        ),
        migrations.RemoveField(
            model_name='product',
            name='picture',
        ),
    ]
