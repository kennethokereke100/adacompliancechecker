"""
Document-level accessibility rules.

This module contains rules for document structure and metadata:
- Document language specification
- Page title requirements
"""

from bs4 import BeautifulSoup
from typing import Optional
from backend.models.violation import Violation


def check_doc_lang_missing(soup: BeautifulSoup) -> Optional[Violation]:
    """
    Check if the HTML element has a lang attribute.
    
    WCAG 2.1 Guideline 3.1.1: Language of Page
    Screen readers need to know the document language to use correct pronunciation.
    This helps users understand content and navigate effectively.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        Violation object if lang attribute is missing or empty, None otherwise
    """
    html_element = soup.find('html')

    if not html_element:
        return Violation(
            ruleId="DOC_LANG_MISSING",
            message="HTML element is missing",
            element="html",
            selector="html",
            codeSnippet="<html>"
        )
    
    lang_value = html_element.get('lang', '').strip()
    if not lang_value:
        return Violation(
            ruleId="DOC_LANG_MISSING",
            message="HTML element must have a non-empty lang attribute to specify the document language",
            element="html",
            selector="html",
            codeSnippet=str(html_element)[:100] + "..." if len(str(html_element)) > 100 else str(html_element)
        )
    
    return None


def check_title_missing(soup: BeautifulSoup) -> Optional[Violation]:
    """
    Check if the document has a meaningful title.
    
    WCAG 2.1 Guideline 2.4.2: Page Titled
    Page titles help users understand the purpose of each page and navigate between tabs.
    Screen readers announce the title when the page loads.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        Violation object if title is missing or empty, None otherwise
    """
    title_element = soup.find('title')

    if not title_element:
        return Violation(
            ruleId="DOC_TITLE_MISSING",
            message="Document must have a title element",
            element="title",
            selector="title",
            codeSnippet="<title></title>"
        )
    
    title_text = title_element.get_text().strip()
    if not title_text:
        return Violation(
            ruleId="DOC_TITLE_MISSING",
            message="Title element must contain descriptive text",
            element="title",
            selector="title",
            codeSnippet=str(title_element)[:100] + "..." if len(str(title_element)) > 100 else str(title_element)
        )
    
    return None
