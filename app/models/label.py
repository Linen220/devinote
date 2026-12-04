

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel


class Label(SQLModel, table=True):
    __tablename__ = "label"
    __table_args__ = (UniqueConstraint(
        "name", "owner_id", name="uq_label_name_owner_id"),)
    
    id: int = Field(default=None, primary_key=True)
    name: str = Field(index=True, min_length=1, max_length=50)
    owner_id: int = Field(foreign_key="user.id", index=True)


class NoteLabelLink(SQLModel, table=True):
    __tablename__ = "note_label_link"
    __table_args__ = (
        UniqueConstraint(
            "note_id", "label_id", 
            name="uq_note_label_link",
        ),
    )
    
    id: int = Field(default=None, primary_key=True)
    note_id: int = Field(foreign_key="note.id")
    label_id: int = Field(foreign_key="label.id")

class LabelCreate(SQLModel):
    name: str
    owner_id: int

class LabelRead(SQLModel):
    id: int
    name: str
    owner_id: int
    model_config = {
        "from_attributes": True
    }