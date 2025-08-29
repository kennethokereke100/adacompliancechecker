"""
Accessibility rules package for ADA Compliance Checker.

This package contains individual accessibility rule modules organized by category:
- document_rules: Document-level accessibility checks
- image_rules: Image accessibility requirements
- link_rules: Link text and purpose validation
- heading_rules: Heading structure and hierarchy
- contrast_rules: Color contrast requirements
"""

from .document_rules import check_doc_lang_missing, check_title_missing
from .image_rules import check_img_alt_missing, check_img_alt_length
from .link_rules import check_link_generic_text
from .heading_rules import check_heading_order, check_heading_multiple_h1
from .contrast_rules import check_color_contrast

__all__ = [
    'check_doc_lang_missing',
    'check_title_missing', 
    'check_img_alt_missing',
    'check_img_alt_length',
    'check_link_generic_text',
    'check_heading_order',
    'check_heading_multiple_h1',
    'check_color_contrast'
]
