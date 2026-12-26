from pydantic import BaseModel


class DocumentSection(BaseModel):
    heading: str
    content: str


class DocumentView(BaseModel):
    id: str
    title: str
    category: str
    sections: list[DocumentSection]
