"""
Image accessibility rules.

This module contains rules for image accessibility requirements:
- Alt text presence and quality
- Alt text length validation
"""

from bs4 import BeautifulSoup
from typing import List
from backend.models.violation import Violation


def check_img_alt_missing(soup: BeautifulSoup) -> List[Violation]:
    """
    Check for images missing alt attributes.
    
    WCAG 2.1 Guideline 1.1.1: Non-text Content
    Images need alt text so screen readers can describe them to users.
    Empty alt="" is acceptable for decorative images but must be intentional.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of Violation objects for images missing alt attributes
    """
    violations = []
    img_elements = soup.find_all('img')

    for img in img_elements:
        alt_value = img.get('alt', '').strip()
        if not alt_value:
            violations.append(Violation(
                ruleId="IMG_ALT_MISSING",
                message="Image must have alt text to describe its content",
                element="img",
                selector="img",
                codeSnippet=str(img)[:100] + "..." if len(str(img)) > 100 else str(img)
            ))
    
    return violations


def check_img_alt_length(soup: BeautifulSoup) -> List[Violation]:
    """
    Check for overly long alt text on images.
    
    WCAG 2.1 Guideline 1.1.1: Non-text Content
    Alt text should be concise and descriptive. Long alt text can be overwhelming
    for screen reader users and defeats the purpose of quick content understanding.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of Violation objects for images with alt text longer than 120 characters
    """
    violations = []
    img_elements = soup.find_all('img')

    for img in img_elements:
        alt_value = img.get('alt', '').strip()
        if len(alt_value) > 120:
            violations.append(Violation(
                ruleId="IMG_ALT_LENGTH",
                message="Alt text should be concise (under 120 characters) for better screen reader experience",
                element="img",
                selector="img",
                codeSnippet=str(img)[:100] + "..." if len(str(img)) > 100 else str(img)
            ))
    
    return violations
