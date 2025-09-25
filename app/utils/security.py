import bleach
from bleach.sanitizer import ALLOWED_TAGS, ALLOWED_ATTRIBUTES

MARKDOWN_TAGS = list(ALLOWED_TAGS) + [
    'p', 'br', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'hr',
    'pre', 'code', 'blockquote', 'ul', 'ol', 'li', 'strong', 'em',
    'table', 'thead', 'tbody', 'tr', 'th', 'td'
]

MARKDOWN_ATTRIBUTES = {
    **ALLOWED_ATTRIBUTES,
    'code': ['class'],
    'span': ['class'],
}

def sanitize_html(html_content):
    if not html_content:
        return ""

    return bleach.clean(
        html_content,
        tags=MARKDOWN_TAGS,
        attributes=MARKDOWN_ATTRIBUTES,
        strip=True
    )
