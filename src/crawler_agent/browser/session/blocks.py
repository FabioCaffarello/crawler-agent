from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, Field

from crawler_agent.browser.session.types import ActionType


class PageSnapshot(BaseModel):
    html_base64: str
    screenshot_base64: str
    visible_texts: List[str] = []
    cookies: List[Dict[str, Any]] = []
    local_storage: Dict[str, str] = {}
    session_storage: Dict[str, str] = {}
    active_element_selector: Optional[str] = None
    extracted_elements: List[str] = []


class NetworkEvent(BaseModel):
    request_url: str
    method: str
    status_code: int
    response_time_ms: float
    headers: Dict[str, Any]
    response_snippet: Optional[str] = None
    type: str = "xhr"


class ConsoleEvent(BaseModel):
    level: str  # info, error, warning
    message: str
    timestamp: float


class InteractionBlock(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    parent_id: Optional[str] = None
    action_type: ActionType
    action_metadata: Dict[str, Any] = {}
    timestamp: float

    pre_context: Optional[PageSnapshot] = None
    post_context: Optional[PageSnapshot] = None

    success: bool = True
    network_events: List[NetworkEvent] = []
    console_events: List[ConsoleEvent] = []
    dom_diff: Optional[str] = None
    threats_detected: List[str] = []
    notes: List[str] = []
