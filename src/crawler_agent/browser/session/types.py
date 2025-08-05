from enum import Enum


class ActionType(str, Enum):
    GOTO = "goto"
    CLICK = "click"
    SCROLL = "scroll"
    TYPE = "type"
    HOVER = "hover"
    WAIT = "wait"
    CAPTURE = "capture"
    CUSTOM = "custom"
