"""
Heading accessibility rules.

This module contains rules for heading structure and hierarchy:
- Heading level sequence validation
- Multiple h1 element detection
"""

from bs4 import BeautifulSoup
from typing import List
from backend.models.violation import Violation


def check_heading_order(soup: BeautifulSoup) -> List[Violation]:
    """
    Check for skipped heading levels in the document.
    
    WCAG 2.1 Guideline 1.3.1: Info and Relationships
    Headings should follow a logical hierarchy (h1 -> h2 -> h3, etc.).
    Skipping levels (h1 -> h3) creates confusion for screen reader users.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of Violation objects for skipped heading levels
    """
    violations = []
    headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])

    for i, heading in enumerate(headings):
        if i == 0:
            continue

        current_level = int(heading.name[1])
        previous_level = int(headings[i-1].name[1])

        if current_level > previous_level + 1:
            violations.append(Violation(
                ruleId="HEADING_ORDER",
                message=f"Heading level {current_level} skips level {previous_level + 1}",
                element=heading.name,
                selector=heading.name,
                codeSnippet=str(heading)[:100] + "..." if len(str(heading)) > 100 else str(heading)
            ))
    
    return violations


def check_heading_multiple_h1(soup: BeautifulSoup) -> List[Violation]:
    """
    Check for multiple h1 elements in the document.
    
    WCAG 2.1 Guideline 1.3.1: Info and Relationships
    Each page should have only one main heading (h1) to establish the primary topic.
    Multiple h1 elements can confuse users about the page's main purpose.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of Violation objects for multiple h1 elements
    """
    violations = []
    h1_elements = soup.find_all('h1')

    if len(h1_elements) > 1:
        for h1 in h1_elements:
            violations.append(Violation(
                ruleId="HEADING_MULTIPLE_H1",
                message="Document should have only one h1 element as the main heading",
                element="h1",
                selector="h1",
                codeSnippet=str(h1)[:100] + "..." if len(str(h1)) > 100 else str(h1)
            ))
    
    return violations
