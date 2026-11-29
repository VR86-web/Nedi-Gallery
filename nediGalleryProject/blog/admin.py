from django.contrib import admin
from django import forms
from django.core.exceptions import ValidationError

from .models import Blog
from .pdf_content import PDFContentError, pdf_to_html


class BlogAdminForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = '__all__'

    def clean_pdf_file(self):
        uploaded_pdf = self.files.get(self.add_prefix('pdf_file'))
        self.converted_pdf_html = None

        if uploaded_pdf:
            try:
                self.converted_pdf_html = pdf_to_html(uploaded_pdf)
            except PDFContentError as error:
                raise ValidationError(str(error)) from error

        return self.cleaned_data['pdf_file']

    def save(self, commit=True):
        blog = super().save(commit=False)

        if self.converted_pdf_html is not None:
            blog.pdf_html = self.converted_pdf_html
        elif not blog.pdf_file:
            blog.pdf_html = ''

        if commit:
            blog.save()
            self.save_m2m()

        return blog

@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    form = BlogAdminForm
    readonly_fields = ['created_at', 'updated_at']
