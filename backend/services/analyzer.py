from bs4 import BeautifulSoup
from typing import List

from backend.models.violation import Violation
from backend.services.rules.document_rules import check_doc_lang_missing, check_title_missing
from backend.services.rules.image_rules import check_img_alt_missing, check_img_alt_length
from backend.services.rules.link_rules import check_link_generic_text
from backend.services.rules.heading_rules import check_heading_order, check_heading_multiple_h1
from backend.services.rules.contrast_rules import check_color_contrast


def analyze_html(html_content: str) -> List[Violation]:
    """
    Analyze HTML content for accessibility violations.
    
    Args:
        html_content: Raw HTML string to analyze
        
    Returns:
        List of Violation objects found during analysis
    """
    soup = BeautifulSoup(html_content, 'lxml')
    violations = []

    lang_violation = check_doc_lang_missing(soup)
    if lang_violation:
        violations.append(lang_violation)

    title_violation = check_title_missing(soup)
    if title_violation:
        violations.append(title_violation)

    violations.extend(check_img_alt_missing(soup))
    violations.extend(check_img_alt_length(soup))

    violations.extend(check_link_generic_text(soup))

    violations.extend(check_heading_order(soup))
    violations.extend(check_heading_multiple_h1(soup))

    violations.extend(check_color_contrast(soup))
    
    return violations
