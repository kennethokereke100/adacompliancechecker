import pytest
from bs4 import BeautifulSoup

# Import backend modules for testing
from backend.services.rules.document_rules import check_doc_lang_missing, check_title_missing
from backend.services.rules.image_rules import check_img_alt_missing, check_img_alt_length
from backend.services.rules.link_rules import check_link_generic_text
from backend.services.rules.heading_rules import check_heading_order, check_heading_multiple_h1
from backend.services.rules.contrast_rules import check_color_contrast
from backend.services.analyzer import analyze_html
from backend.models.violation import Violation


class TestDocLangMissing:
    """Test cases for document language missing rule."""
    
    def test_missing_html_element(self):
        """Should detect when HTML element is missing."""
        # BeautifulSoup automatically wraps content in html/body tags, so we need to test differently
        soup = BeautifulSoup("", 'lxml')
        # Remove the html element that BeautifulSoup creates
        if soup.html:
            soup.html.unwrap()
        result = check_doc_lang_missing(soup)
        assert result is not None
        assert result.ruleId == "DOC_LANG_MISSING"
        assert "HTML element is missing" in result.message
    
    def test_missing_lang_attribute(self):
        """Should detect when lang attribute is missing."""
        soup = BeautifulSoup("<html><head><title>Test</title></head><body></body></html>", 'lxml')
        result = check_doc_lang_missing(soup)
        assert result is not None
        assert result.ruleId == "DOC_LANG_MISSING"
        assert "lang attribute" in result.message
    
    def test_empty_lang_attribute(self):
        """Should detect when lang attribute is empty."""
        soup = BeautifulSoup('<html lang=""><head><title>Test</title></head><body></body></html>', 'lxml')
        result = check_doc_lang_missing(soup)
        assert result is not None
        assert result.ruleId == "DOC_LANG_MISSING"
    
    def test_valid_lang_attribute(self):
        """Should pass when lang attribute is present and non-empty."""
        soup = BeautifulSoup('<html lang="en"><head><title>Test</title></head><body></body></html>', 'lxml')
        result = check_doc_lang_missing(soup)
        assert result is None


class TestTitleMissing:
    """Test cases for document title missing rule."""
    
    def test_missing_title_element(self):
        """Should detect when title element is missing."""
        soup = BeautifulSoup("<html><head></head><body></body></html>", 'lxml')
        result = check_title_missing(soup)
        assert result is not None
        assert result.ruleId == "DOC_TITLE_MISSING"
        assert "title element" in result.message
    
    def test_empty_title_text(self):
        """Should detect when title element is empty."""
        soup = BeautifulSoup("<html><head><title></title></head><body></body></html>", 'lxml')
        result = check_title_missing(soup)
        assert result is not None
        assert result.ruleId == "DOC_TITLE_MISSING"
        assert "descriptive text" in result.message
    
    def test_valid_title(self):
        """Should pass when title element has content."""
        soup = BeautifulSoup("<html><head><title>Test Page</title></head><body></body></html>", 'lxml')
        result = check_title_missing(soup)
        assert result is None


class TestImgAltMissing:
    """Test cases for image alt text missing rule."""
    
    def test_missing_alt_attribute(self):
        """Should detect when img has no alt attribute."""
        soup = BeautifulSoup('<img src="test.jpg">', 'lxml')
        results = check_img_alt_missing(soup)
        assert len(results) == 1
        assert results[0].ruleId == "IMG_ALT_MISSING"
    
    def test_empty_alt_attribute(self):
        """Should detect when img has empty alt attribute."""
        soup = BeautifulSoup('<img src="test.jpg" alt="">', 'lxml')
        results = check_img_alt_missing(soup)
        assert len(results) == 1
        assert results[0].ruleId == "IMG_ALT_MISSING"
    
    def test_valid_alt_attribute(self):
        """Should pass when img has non-empty alt attribute."""
        soup = BeautifulSoup('<img src="test.jpg" alt="Test image">', 'lxml')
        results = check_img_alt_missing(soup)
        assert len(results) == 0
    
    def test_multiple_images(self):
        """Should detect violations for multiple images."""
        soup = BeautifulSoup('<img src="1.jpg"><img src="2.jpg" alt="Valid">', 'lxml')
        results = check_img_alt_missing(soup)
        assert len(results) == 1  # Only first image missing alt


class TestImgAltLength:
    """Test cases for image alt text length rule."""
    
    def test_long_alt_text(self):
        """Should detect when alt text is longer than 120 characters."""
        long_alt = "A" * 121
        soup = BeautifulSoup(f'<img src="test.jpg" alt="{long_alt}">', 'lxml')
        results = check_img_alt_length(soup)
        assert len(results) == 1
        assert results[0].ruleId == "IMG_ALT_LENGTH"
    
    def test_valid_alt_length(self):
        """Should pass when alt text is 120 characters or less."""
        valid_alt = "A" * 120
        soup = BeautifulSoup(f'<img src="test.jpg" alt="{valid_alt}">', 'lxml')
        results = check_img_alt_length(soup)
        assert len(results) == 0


class TestLinkGenericText:
    """Test cases for generic link text rule."""
    
    def test_generic_link_text(self):
        """Should detect generic link text."""
        soup = BeautifulSoup('<a href="/test">click here</a>', 'lxml')
        results = check_link_generic_text(soup)
        assert len(results) == 1
        assert results[0].ruleId == "LINK_GENERIC_TEXT"
    
    def test_valid_link_text(self):
        """Should pass when link text is descriptive."""
        soup = BeautifulSoup('<a href="/test">Learn about our services</a>', 'lxml')
        results = check_link_generic_text(soup)
        assert len(results) == 0
    
    def test_multiple_generic_links(self):
        """Should detect multiple generic links."""
        soup = BeautifulSoup('<a href="/1">click here</a><a href="/2">read more</a>', 'lxml')
        results = check_link_generic_text(soup)
        assert len(results) == 2


class TestHeadingOrder:
    """Test cases for heading order rule."""
    
    def test_skipped_heading_level(self):
        """Should detect when heading levels are skipped."""
        soup = BeautifulSoup('<h1>Main</h1><h3>Skipped h2</h3>', 'lxml')
        results = check_heading_order(soup)
        assert len(results) == 1
        assert results[0].ruleId == "HEADING_ORDER"
        assert "skips level 2" in results[0].message
    
    def test_valid_heading_order(self):
        """Should pass when heading levels are sequential."""
        soup = BeautifulSoup('<h1>Main</h1><h2>Sub</h2><h3>Sub-sub</h3>', 'lxml')
        results = check_heading_order(soup)
        assert len(results) == 0
    
    def test_first_heading_any_level(self):
        """Should pass when first heading is any level."""
        soup = BeautifulSoup('<h2>First heading</h2><h3>Second</h3>', 'lxml')
        results = check_heading_order(soup)
        assert len(results) == 0


class TestHeadingMultipleH1:
    """Test cases for multiple h1 elements rule."""
    
    def test_multiple_h1_elements(self):
        """Should detect multiple h1 elements."""
        soup = BeautifulSoup('<h1>First</h1><h1>Second</h1>', 'lxml')
        results = check_heading_multiple_h1(soup)
        assert len(results) == 2
        assert all(r.ruleId == "HEADING_MULTIPLE_H1" for r in results)
    
    def test_single_h1_element(self):
        """Should pass when only one h1 element exists."""
        soup = BeautifulSoup('<h1>Main</h1><h2>Sub</h2>', 'lxml')
        results = check_heading_multiple_h1(soup)
        assert len(results) == 0
    
    def test_no_h1_elements(self):
        """Should pass when no h1 elements exist."""
        soup = BeautifulSoup('<h2>Sub</h2><h3>Sub-sub</h3>', 'lxml')
        results = check_heading_multiple_h1(soup)
        assert len(results) == 0


class TestColorContrast:
    """Test cases for color contrast rule."""
    
    def test_low_contrast_text(self):
        """Should detect low contrast text."""
        soup = BeautifulSoup('<p style="color: lightgreen; background-color: green;">Text</p>', 'lxml')
        results = check_color_contrast(soup)
        assert len(results) == 1
        assert results[0].ruleId == "COLOR_CONTRAST"
    
    def test_high_contrast_text(self):
        """Should pass when contrast is sufficient."""
        soup = BeautifulSoup('<p style="color: black; background-color: white;">Text</p>', 'lxml')
        results = check_color_contrast(soup)
        assert len(results) == 0
    
    def test_large_text_lower_threshold(self):
        """Should use lower threshold for large text."""
        soup = BeautifulSoup('<p style="color: #90EE90; background-color: #228B22; font-size: 18px;">Large text</p>', 'lxml')
        results = check_color_contrast(soup)
        # This should pass because 3.10:1 meets the 3.0:1 requirement for large text
        assert len(results) == 0
    
    def test_missing_style_attributes(self):
        """Should pass when no style attributes are present."""
        soup = BeautifulSoup('<p>Plain text</p>', 'lxml')
        results = check_color_contrast(soup)
        assert len(results) == 0


class TestAnalyzerIntegration:
    """Integration tests for the complete analyzer."""
    
    def test_multiple_violations(self):
        """Should detect multiple types of violations."""
        html = '<html><head><title>Page</title></head><body><h1>Main</h1><h3>Skipped</h3><h1>Second</h1><img src="/logo.png"><p style="color: lightgreen; background-color: green;">Low contrast</p><a href="/more">click here</a></body></html>'
        results = analyze_html(html)
        assert len(results) >= 6  # Multiple violations expected
        rule_ids = [r.ruleId for r in results]
        assert "DOC_LANG_MISSING" in rule_ids
        assert "HEADING_ORDER" in rule_ids
        assert "HEADING_MULTIPLE_H1" in rule_ids
        assert "IMG_ALT_MISSING" in rule_ids
        assert "COLOR_CONTRAST" in rule_ids
        assert "LINK_GENERIC_TEXT" in rule_ids
    
    def test_valid_html_no_violations(self):
        """Should pass when HTML is fully compliant."""
        html = '<html lang="en"><head><title>Test Page</title></head><body><h1>Main Heading</h1><h2>Sub Heading</h2><img src="/logo.png" alt="Company logo"><p style="color: #000000; background-color: #FFFFFF;"><a href="/more">Learn about our services</a></p></body></html>'
        results = analyze_html(html)
        assert len(results) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
