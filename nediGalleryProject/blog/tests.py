from io import BytesIO
import tempfile

import pymupdf
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from nediGalleryProject.blog.admin import BlogAdminForm
from nediGalleryProject.blog.models import Blog


class BlogDocumentTests(TestCase):
    def test_blog_list_picture_links_to_single_blog(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                image_buffer = BytesIO()
                Image.new('RGB', (2, 2), 'red').save(image_buffer, format='PNG')
                blog = Blog.objects.create(
                    title='A blog post',
                    picture=SimpleUploadedFile(
                        'cover.png',
                        image_buffer.getvalue(),
                        content_type='image/png',
                    ),
                    pdf_file=SimpleUploadedFile(
                        'article.pdf', b'pdf file', content_type='application/pdf'
                    ),
                )

                response = self.client.get(reverse('blog:blog-list'))

                self.assertEqual(response.status_code, 200)
                self.assertContains(
                    response,
                    f'<a href="{blog.get_absolute_url()}">'
                    f'<img src="{blog.picture.url}" class="card-img-top" '
                    f'alt="{blog.title}"></a>',
                    html=True,
                )
                self.assertNotContains(response, 'PDF article')

    def test_uploaded_pdf_is_converted_to_article_text_and_images(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                image_buffer = BytesIO()
                Image.new('RGB', (2, 2), 'red').save(image_buffer, format='PNG')

                document = pymupdf.open()
                page = document.new_page()
                page.insert_text((72, 72), 'Article text from the PDF.')
                page.insert_image(
                    pymupdf.Rect(72, 100, 100, 128),
                    stream=image_buffer.getvalue(),
                )
                pdf_bytes = document.tobytes()
                document.close()

                form = BlogAdminForm(
                    data={
                        'title': 'A PDF article',
                        'slug': '',
                        'content': '',
                        'published': timezone.now().strftime('%Y-%m-%d %H:%M:%S'),
                    },
                    files={
                        'picture': SimpleUploadedFile(
                            'cover.png',
                            image_buffer.getvalue(),
                            content_type='image/png',
                        ),
                        'pdf_file': SimpleUploadedFile(
                            'article.pdf', pdf_bytes, content_type='application/pdf'
                        ),
                    },
                )
                self.assertTrue(form.is_valid(), form.errors)
                blog = form.save()

                response = self.client.get(blog.get_absolute_url())

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'Article text from the PDF.')
                self.assertContains(response, '<img', html=False)
                self.assertContains(response, 'data:image/png;base64,')
                self.assertNotContains(response, '<iframe', html=False)
                self.assertNotContains(response, 'Open or download this PDF')

    def test_existing_pdf_is_converted_on_first_view(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                document = pymupdf.open()
                page = document.new_page()
                page.insert_text((72, 72), 'Previously uploaded PDF text.')
                pdf_bytes = document.tobytes()
                document.close()

                image_buffer = BytesIO()
                Image.new('RGB', (2, 2), 'red').save(image_buffer, format='PNG')
                blog = Blog.objects.create(
                    title='An existing PDF article',
                    picture=SimpleUploadedFile(
                        'cover.png',
                        image_buffer.getvalue(),
                        content_type='image/png',
                    ),
                    pdf_file=SimpleUploadedFile(
                        'existing.pdf', pdf_bytes, content_type='application/pdf'
                    ),
                )

                response = self.client.get(blog.get_absolute_url())

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'Previously uploaded PDF text.')
                blog.refresh_from_db()
                self.assertIn('Previously uploaded PDF text.', blog.pdf_html)

    def test_text_content_remains_available_for_existing_blog_posts(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                blog = Blog.objects.create(
                    title='A text article',
                    picture=SimpleUploadedFile(
                        'cover.jpg', b'cover-image', content_type='image/jpeg'
                    ),
                    content='Existing article text.',
                )

                response = self.client.get(blog.get_absolute_url())

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'Existing article text.')
                self.assertNotContains(response, '<iframe', html=False)
