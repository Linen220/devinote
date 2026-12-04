from sqlmodel import Session, delete, select
from app.models.label import NoteLabelLink
from app.models.note import Note

class NoteRepository:
    def __init__(self, session: Session):
        self.session = session
    
    def list_owned(self, owner_id: int) -> list[Note]:
        statement = select(Note).where(Note.owner_id == owner_id).order_by(Note.id.desc())
        return self.session.exec(statement).all()

    def get_by_id(self, note_id: int) -> Note | None:
        return self.session.get(Note, note_id)

    def create(self, note: Note) -> Note:
        self.session.add(note)
        self.session.commit()
        self.session.refresh(note)
        return note
    
    def update(self, note: Note) -> Note:
        self.session.add(note)
        self.session.commit()
        self.session.refresh(note)
        return note

    def delete(self, note: Note) -> None:
        statement = delete(NoteLabelLink).where(NoteLabelLink.note_id == note.id)
        self.session.exec(statement)
        self.session.delete(note)
        self.session.commit()
        
    def replace_labels(self, owner_id: int, note_id: int, label_ids: list[int]) -> None:
        self.session.exec(delete(NoteLabelLink).where(NoteLabelLink.note_id == note_id))
        
        for label in set(label_ids or []):
            self.session.add(NoteLabelLink(note_id=note_id, label_id=label))
        
        self.session.commit()
        
    def list_by_ids(self, note_ids: list[int]) -> list[Note]:
        statement = select(Note).where(Note.id.in_(set(note_ids)))
        return self.session.exec(statement).all()