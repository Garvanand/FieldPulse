"""
ExoML Schema.
Type-safe generation of Exotel Markup Language.
"""
from typing import Union, List, Optional
from pydantic import BaseModel

class ExoMLPlay(BaseModel):
    url: str
    loop: int = 1
    
    def to_xml(self) -> str:
        return f'<Play loop="{self.loop}">{self.url}</Play>'

class ExoMLRecord(BaseModel):
    action: str
    method: str = "POST"
    max_length: int = 30
    finish_on_key: str = "#"
    play_beep: bool = True
    transcribe: bool = False
    
    def to_xml(self) -> str:
        beep = "true" if self.play_beep else "false"
        transcribe = "true" if self.transcribe else "false"
        return f'<Record action="{self.action}" method="{self.method}" maxLength="{self.max_length}" finishOnKey="{self.finish_on_key}" playBeep="{beep}" transcribe="{transcribe}" />'

class ExoMLSay(BaseModel):
    text: str
    language: str = "hi-IN"
    
    def to_xml(self) -> str:
        return f'<Say language="{self.language}">{self.text}</Say>'

class ExoMLHangup(BaseModel):
    def to_xml(self) -> str:
        return "<Hangup/>"

class ExoMLRedirect(BaseModel):
    url: str
    method: str = "POST"
    
    def to_xml(self) -> str:
        return f'<Redirect method="{self.method}">{self.url}</Redirect>'

class ExoMLResponse(BaseModel):
    elements: List[Union[ExoMLPlay, ExoMLRecord, ExoMLSay, ExoMLHangup, ExoMLRedirect]]

    def to_xml(self) -> str:
        """Generate valid ExoML XML string"""
        inner = "\n    ".join(el.to_xml() for el in self.elements)
        return f'<?xml version="1.0" encoding="UTF-8"?>\n<Response>\n    {inner}\n</Response>'
