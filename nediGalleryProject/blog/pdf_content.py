import base64
from html import escape

import pymupdf


class PDFContentError(ValueError):
    pass


def pdf_to_html(pdf_file):
    file_position = pdf_file.tell()
    pdf_file.seek(0)

    try:
        pdf_bytes = pdf_file.read()
        with pymupdf.open(stream=pdf_bytes, filetype='pdf') as document:
            if document.needs_pass:
                raise PDFContentError('Password-protected PDFs are not supported.')

            page_content = []
            for page_number, page in enumerate(document, start=1):
                blocks = sorted(
                    page.get_text('dict')['blocks'],
                    key=lambda block: (
                        block.get('bbox', (0, 0, 0, 0))[1],
                        block.get('bbox', (0, 0, 0, 0))[0],
                    ),
                )
                elements = []

                for block in blocks:
                    if block.get('type') == 0:
                        lines = [
                            ''.join(
                                span.get('text', '')
                                for span in line.get('spans', [])
                            )
                            for line in block.get('lines', [])
                        ]
                        text = '\n'.join(line for line in lines if line.strip())
                        if text:
                            escaped_text = escape(text).replace('\n', '<br>')
                            elements.append(f'<p>{escaped_text}</p>')
                    elif block.get('type') == 1 and block.get('image'):
                        pixmap = pymupdf.Pixmap(block['image'])
                        if pixmap.n - pixmap.alpha > 3:
                            pixmap = pymupdf.Pixmap(pymupdf.csRGB, pixmap)
                        image_data = base64.b64encode(
                            pixmap.tobytes('png')
                        ).decode('ascii')
                        elements.append(
                            '<p><img '
                            f'src="data:image/png;base64,{image_data}" '
                            f'alt="Image from PDF page {page_number}" '
                            'style="max-width:100%;height:auto"></p>'
                        )

                if elements:
                    page_content.append(
                        '<section class="pdf-article-page">'
                        + ''.join(elements)
                        + '</section>'
                    )

            if not page_content:
                raise PDFContentError(
                    'No readable text or images were found in this PDF.'
                )

            return ''.join(page_content)
    except (pymupdf.FileDataError, pymupdf.EmptyFileError) as error:
        raise PDFContentError('The uploaded file is not a readable PDF.') from error
    finally:
        pdf_file.seek(file_position)
