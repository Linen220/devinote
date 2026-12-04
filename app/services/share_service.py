
from http.client import HTTPException

from sqlmodel import Session

from app.models.share import ShareRole
from app.repositories.label_repository import LabelRepository
from app.repositories.note_repository import NoteRepository
from app.repositories.share_repository import ShareRepository


class ShareService:
    def __init__(self, session: Session):
        self.shares = ShareRepository(session)
        self.notes = NoteRepository(session)
        self.labels = LabelRepository(session)
        
    
    def share_note(self, owner_id: int, note_id: int, target_user_id: int, role: ShareRole) -> None:
        note = self.notes.get_by_id(note_id)
        
        if not note or note.owner_id != owner_id:
            raise HTTPException(status_code=404, detail="Note not found or user does not have permission to share this note")
        
        share = self.shares.upsert_note_share(note_id=note_id, target_user_id=target_user_id, role=role.value if hasattr(role, 'value') else role)
        
        return share
    
    
    def unshare_note(self, owner_id: int, note_id: int, target_user_id: int) -> None:
        note = self.notes.get_by_id(note_id)
        
        if not note or note.owner_id != owner_id:
            raise HTTPException(status_code=404, detail="Note not found or user does not have permission to unshare this note")
        
        self.shares.remove_note_share(note_id=note_id, target_user_id=target_user_id)
        
    def share_label(self, owner_id: int, label_id: int, target_user_id: int, role: ShareRole) -> None:
        label = self.labels.get_label_by_id(label_id)
        
        if not label or label.owner_id != owner_id:
            raise HTTPException(status_code=404, detail="Label not found or user does not have permission to share this label")
        
        share = self.shares.upsert_label_share(label_id=label_id, target_user_id=target_user_id, role=role.value if hasattr(role, 'value') else role)
        
        return share
    
    def unshare_label(self, owner_id: int, label_id: int, target_user_id: int) -> None:
        label = self.labels.get_label_by_id(label_id)
        
        if not label or label.owner_id != owner_id:
            raise HTTPException(status_code=404, detail="Label not found or user does not have permission to unshare this label")
        
        self.shares.remove_label_share(label_id=label_id, target_user_id=target_user_id)