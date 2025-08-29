"""
Link accessibility rules.

This module contains rules for link text and purpose validation:
- Generic link text detection
- Link purpose clarity requirements
"""

from bs4 import BeautifulSoup
from typing import List
from backend.models.violation import Violation


def check_link_generic_text(soup: BeautifulSoup) -> List[Violation]:
    """
    Check for links with generic text that lacks context.
    
    WCAG 2.1 Guideline 2.4.4: Link Purpose (In Context)
    Links must have descriptive text that makes their purpose clear.
    Generic phrases like "click here" or "read more" don't provide context.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of Violation objects for links with generic text
    """
    violations = []
    link_elements = soup.find_all('a')

    generic_phrases = [
        'click here', 'click', 'here', 'read more', 'read', 'more',
        'learn more', 'learn', 'continue', 'next', 'previous',
        'link', 'this', 'that', 'link to', 'go to', 'visit'
    ]

    for link in link_elements:
        link_text = link.get_text().strip().lower()
        if link_text in generic_phrases:
            violations.append(Violation(
                ruleId="LINK_GENERIC_TEXT",
                message="Link text should be descriptive and indicate the link's purpose",
                element="a",
                selector="a",
                codeSnippet=str(link)[:100] + "..." if len(str(link)) > 100 else str(link)
            ))
    
    return violations
