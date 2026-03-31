from typing import TypedDict, Optional
from pydantic import BaseModel

class WorkflowState(TypedDict):
    """
    Shared state object for the Multi-Agent pipeline.
    This exists only during a single request lifecycle.
    """
    PROMPT: str                     # Raw user input
    mode: Optional[str]             # Food Safety vs Productivity
    research_data: Optional[str]    # Researcher output
    inspection_result: Optional[dict] # Inspector output (Issue, Risk, Rec.)
    final_response: Optional[str]   # Clean user-facing text
