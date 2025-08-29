# ADA Compliance Checker

A comprehensive web application for analyzing HTML content for accessibility violations, built with FastAPI backend and React frontend.

## Project Overview

The ADA Compliance Checker helps developers and content creators ensure their web content meets WCAG 2.1 accessibility guidelines. The application analyzes HTML content and identifies potential accessibility violations, providing clear guidance on how to fix issues.

## Accessibility Rules Implemented

The system currently checks for 8 key accessibility violations:

1. **Document Language Check** (`DOC_LANG_MISSING`): Verifies that the `<html>` element has a non-empty `lang` attribute (WCAG 2.1 Guideline 3.1.1)
2. **Document Title Check** (`DOC_TITLE_MISSING`): Verifies that the document has a meaningful `<title>` element (WCAG 2.1 Guideline 2.4.2)
3. **Image Alt Text Missing** (`IMG_ALT_MISSING`): Checks for images missing alt attributes (WCAG 2.1 Guideline 1.1.1)
4. **Image Alt Text Length** (`IMG_ALT_LENGTH`): Ensures alt text is concise (under 120 characters) for better screen reader experience (WCAG 2.1 Guideline 1.1.1)
5. **Generic Link Text** (`LINK_GENERIC_TEXT`): Identifies links with generic text like "click here" or "read more" (WCAG 2.1 Guideline 2.4.4)
6. **Heading Order** (`HEADING_ORDER`): Ensures heading levels are sequential (h1→h2→h3) without skipping levels (WCAG 2.1 Guideline 1.3.1)
7. **Multiple H1 Elements** (`HEADING_MULTIPLE_H1`): Checks that only one `<h1>` element exists per page (WCAG 2.1 Guideline 1.3.1)
8. **Color Contrast** (`COLOR_CONTRAST`): Verifies text contrast meets WCAG requirements (4.5:1 normal, 3.0:1 large text) (WCAG 2.1 Guideline 1.4.3)

## Dependencies

### Backend Dependencies
- **FastAPI 0.104.1**: Modern web framework for building APIs
- **Uvicorn 0.24.0**: ASGI server for running FastAPI applications
- **BeautifulSoup4 4.12.2**: HTML/XML parsing library
- **lxml 4.9.3**: High-performance XML/HTML parser
- **Pydantic 2.5.0**: Data validation and settings management
- **Requests 2.31.0**: HTTP library for API testing
- **Pytest 7.4.3**: Testing framework for unit and integration tests

### Frontend Dependencies
- **Node.js 18+**: JavaScript runtime
- **npm**: Package manager for Node.js

## Backend Setup and Running

### Prerequisites
- Python 3.11.9 (managed by pyenv)
- Virtual environment

### Step-by-Step Instructions

1. **Set up Python environment**:
   ```bash
   pyenv local 3.11.9
   python -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install --upgrade pip setuptools wheel
   pip install fastapi==0.104.1 uvicorn==0.24.0 beautifulsoup4==4.12.2 lxml==4.9.3 pydantic==2.5.0 requests==2.31.0 pytest==7.4.3
   ```

3. **Start the FastAPI server**:
   ```bash
   # Option 1: Using the convenience script (recommended)
   ./run_backend.sh
   
   # Option 2: Direct uvicorn command
   source .venv/bin/activate
   uvicorn backend.app:app --reload
   ```

4. **Verify the server is running**:
   - Health check: http://localhost:8000/
   - API documentation: http://localhost:8000/docs

**Important: Open two terminals when running the project. One terminal should activate the backend and start the FastAPI server, and the other terminal should start the React frontend.**

## Frontend Setup and Running

### Prerequisites
- Node.js 18+ and npm

### Step-by-Step Instructions

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start the React development server**:
   ```bash
   npm start
   ```

4. **Access the application**:
   - Frontend: http://localhost:3000
   - The React app will automatically proxy API calls to the backend at http://localhost:8000

**Important: Open two terminals when running the project. One terminal should activate the backend and start the FastAPI server, and the other terminal should start the React frontend.**

## What the Application Looks Like

![ADA Compliance Checker Interface](frontend/public/adacompliancechecker.png)

This is what users see once the frontend and backend are running in separate terminals. The interface provides a clean, two-column layout with HTML input on the left and accessibility violation results on the right.

## Example Results

### Failing HTML Example

The following HTML contains multiple accessibility violations:

```html
<html lang="">
  <head>
    <title></title>
  </head>
  <body>
    <h1 style="color: lightgreen; background-color: green;">Welcome</h1>
    <h3>Our Services</h3>
    <img src="/logo.png" alt="">
    <p>To learn more about our offerings, <a href="/more">click here</a>.</p>
  </body>
</html>
```

This produces multiple violations including missing lang attribute, missing title text, missing alt text, low color contrast, and generic link text.

![Violation Results](frontend/public/results.png)

### Passing HTML Example

The following HTML passes all accessibility checks:

```html
<html lang="en">
  <head>
    <title>Accessible Page</title>
  </head>
  <body>
    <h1 style="color: black; background-color: white;">Welcome</h1>
    <h2>Our Services</h2>
    <img src="/logo.png" alt="Company logo">
    <p>To learn more, <a href="/more">Explore our services</a>.</p>
  </body>
</html>
```

This returns no violations and confirms the checker does not produce false positives.

## Testing the API

You can test the `/analyze` endpoint using curl:

```bash
# Test with multiple violations
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"html": "<html><head><title>Page</title></head><body><h1>Main</h1><h3>Skipped</h3><h1>Second</h1><img src=\"/logo.png\"><p style=\"color: lightgreen; background-color: green;\">Low contrast</p><a href=\"/more\">click here</a></body></html>"}'

# Test with valid HTML
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"html": "<html lang=\"en\"><head><title>Test Page</title></head><body><h1>Main Heading</h1><h2>Sub Heading</h2><img src=\"/logo.png\" alt=\"Company logo\"><p style=\"color: #000000; background-color: #FFFFFF;\"><a href=\"/more\">Learn about our services</a></p></body></html>"}'
```

## Added Bonus Features

### Error Handling and Input Validation

The API includes robust error handling that validates incoming requests before processing. When the "html" field is missing or empty in the request body, the system returns a clear 400 Bad Request error with descriptive messaging instead of crashing. This predictable error contract makes integration with the frontend more reliable and provides better debugging information for developers.

### Logging

Request-level logging has been implemented throughout the application to track inputs and simplify debugging during frontend integration. Each API call is logged with relevant details, making it easier to trace issues and understand usage patterns. This logging infrastructure supports both development and production environments.

### Unit Tests

Comprehensive unit tests have been added to verify that each accessibility rule correctly identifies violations while passing valid input. These tests prevent regressions when code changes are made and ensure the rule engine maintains accuracy. The test suite includes edge cases and validates the complete violation detection pipeline.

### Developer Experience

The project includes several developer experience improvements that streamline the development workflow. A Makefile and run script simplify starting the backend server, while the README provides clear curl examples and setup instructions. These additions make it easier for new developers to understand and contribute to the project, reflecting real-world development practices where onboarding and maintainability are priorities.

### CORS Support

While not part of the original requirements, I added CORS middleware to the backend so the React frontend can communicate with the FastAPI server during development without cross origin issues. This makes the integration smooth and realistic for a modern web application.

These bonus features extend beyond the core assignment requirements but were implemented to demonstrate professional development practices and create a more robust, maintainable codebase.

## Developer Commands

This was not part of the requirements but I added it as a bonus to make the project easier for developers to work with.

The project includes a Makefile that provides convenient shortcuts for common development tasks. These commands simplify running tests, starting the backend, and managing the development workflow.

**make test**
Run all unit tests with pytest. This executes the comprehensive test suite that validates each accessibility rule and ensures the analyzer functions correctly.

**make test-quiet**
Run unit tests in quiet mode with less output. Useful for quick verification during development when you don't need detailed test information.

**make integration**
Run integration tests. This requires the backend server to be running first. These tests verify the complete API functionality by making actual HTTP requests to the running server.

**make run**
Start the FastAPI server. This launches the backend development server with hot reloading enabled, making it ready to accept API requests.

**make help**
Show all available Makefile commands. This displays the complete list of available shortcuts and their descriptions for quick reference.
