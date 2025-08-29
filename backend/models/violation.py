from pydantic import BaseModel
from typing import Optional


class Violation(BaseModel):
    """Represents an accessibility violation found during HTML analysis."""
    
    ruleId: str
    message: str
    element: str
    selector: str
    codeSnippet: str
