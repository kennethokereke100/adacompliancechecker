"""
Color contrast accessibility rules.

This module contains rules for color contrast requirements:
- WCAG 2.1 contrast ratio validation
- Text size consideration for contrast thresholds
"""

from bs4 import BeautifulSoup
from typing import List, Tuple, Optional
from backend.models.violation import Violation


def color_name_to_rgb(color_name: str) -> Optional[Tuple[int, int, int]]:
    """Convert CSS color name to RGB tuple."""
    color_map = {
        'black': (0, 0, 0),
        'white': (255, 255, 255),
        'red': (255, 0, 0),
        'green': (0, 128, 0),
        'blue': (0, 0, 255),
        'yellow': (255, 255, 0),
        'cyan': (0, 255, 255),
        'magenta': (255, 0, 255),
        'gray': (128, 128, 128),
        'grey': (128, 128, 128),
        'lightgreen': (144, 238, 144),
        'lightblue': (173, 216, 230),
        'lightgray': (211, 211, 211),
        'lightgrey': (211, 211, 211),
        'darkgreen': (0, 100, 0),
        'darkblue': (0, 0, 139),
        'darkgray': (169, 169, 169),
        'darkgrey': (169, 169, 169),
    }
    return color_map.get(color_name.lower())


def parse_color(color_value: str) -> Optional[Tuple[int, int, int]]:
    """Parse color value to RGB tuple."""
    color_value = color_value.strip()
    
    if color_value.startswith('#'):
        hex_color = color_value.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join([c*2 for c in hex_color])
        if len(hex_color) == 6:
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    if color_value.startswith('rgb(') and color_value.endswith(')'):
        rgb_values = color_value[4:-1].split(',')
        if len(rgb_values) == 3:
            return tuple(int(v.strip()) for v in rgb_values)
    
    return color_name_to_rgb(color_value)


def get_luminance(r: int, g: int, b: int) -> float:
    """Calculate relative luminance of a color."""
    def normalize(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    
    return 0.2126 * normalize(r) + 0.7152 * normalize(g) + 0.0722 * normalize(b)


def get_contrast_ratio(l1: float, l2: float) -> float:
    """Calculate contrast ratio between two luminances."""
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def is_large_text(element) -> bool:
    """Check if text is considered large for contrast requirements."""
    style = element.get('style', '')
    font_size = None
    font_weight = None
    
    if 'font-size:' in style:
        font_size = style.split('font-size:')[1].split(';')[0].strip()
    
    if 'font-weight:' in style:
        font_weight = style.split('font-weight:')[1].split(';')[0].strip()
    
    return font_size or (font_weight and ('14px' in style or '0.875rem' in style))


def check_color_contrast(soup: BeautifulSoup) -> List[Violation]:
    """
    Check for insufficient color contrast between text and background.
    
    WCAG 2.1 Guideline 1.4.3: Contrast (Minimum)
    Text must have sufficient contrast against its background for readability.
    Normal text requires 4.5:1 ratio, large text requires 3:1 ratio.
    
    Args:
        soup: BeautifulSoup object of the HTML document
        
    Returns:
        List of Violation objects for insufficient contrast
    """
    violations = []
    styled_elements = soup.find_all(attrs={'style': True})

    for element in styled_elements:
        style = element.get('style', '')

        color = None
        background_color = None

        if 'color:' in style:
            color_match = style.split('color:')[1].split(';')[0].strip()
            color = parse_color(color_match)

        if 'background-color:' in style:
            bg_match = style.split('background-color:')[1].split(';')[0].strip()
            background_color = parse_color(bg_match)

        if color and background_color:
            l1 = get_luminance(*color)
            l2 = get_luminance(*background_color)
            contrast_ratio = get_contrast_ratio(l1, l2)

            required_contrast = 3.0 if is_large_text(element) else 4.5

            if contrast_ratio < required_contrast:
                violations.append(Violation(
                    ruleId="COLOR_CONTRAST",
                    message=f"Text contrast ratio {contrast_ratio:.1f}:1 is below required {required_contrast}:1",
                    element=element.name,
                    selector=element.name,
                    codeSnippet=str(element)[:100] + "..." if len(str(element)) > 100 else str(element)
                ))
    
    return violations
