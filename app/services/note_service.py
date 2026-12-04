
from http.client import HTTPException

from sentry_sdk.session import Session

from app.models.note import Note, NoteCreate
from app.models.share import ShareRole
from app.repositories.label_repository import LabelRepository
from app.repositories.note_repository import NoteRepository
from app.repositories.share_repository import ShareRepository

class NoteService:
    def __init__(self, session: Session):
        self.session = session
        self.notes = NoteRepository(session)
        self.labels = LabelRepository(session)
        self.shares = ShareRepository(session)
        
    # Permisos  
    def user_can_read(self, user_id: int, note: Note) -> bool:
        if note.owner_id == user_id:
            return True

        if self.shares.has_note_share(note_id = note.id, user_id = user_id):
            return True
        
        label_ids = self.labels.list_label_ids_for_note(note_id = note.id)
        
        return self.shares.has_any_label_share(label_ids = label_ids, user_id = user_id)
    
    def user_can_edit(self, user_id: int, note: Note) -> bool:
        if note.owner_id == user_id:
            return True

        if self.shares.has_note_share(note_id = note.id, user_id = user_id, role=ShareRole.EDIT):
            return True
        
        label_ids = self.labels.list_label_ids_for_note(note_id = note.id)
        
        return self.shares.has_any_label_share(label_ids = label_ids, user_id = user_id, role = ShareRole.EDIT)
    
    
    def list_visible(self, user_id: int) -> list[Note]:
        owned = self.notes.list_owned(owner_id = user_id)
        
        direct_ids = self.shares.list_note_ids_shared_directly(user_id = user_id)
        
        shared_label_ids = self.shares.list_label_ids_shared_with_user(user_id = user_id)
        ids_by_label = self.labels.list_note_ids_by_label_ids(label_ids = shared_label_ids)
    
        combined_ids = [*direct_ids, *ids_by_label]
        shared = self.notes.list_by_ids(note_ids = combined_ids)
        
        combined = {note.id: note for note in owned}
        
        for note in shared:
            combined.setdefault(note.id, note) 
    
        return sorted(combined.values(), key=lambda n: n.id, reverse=True)
    
    def create(self, owner_id: int, payload: NoteCreate) -> Note:
        note = self.notes.create(
            Note(
                owner_id=owner_id,
                **payload.model_dump(exclude={"label_ids"})
            )
        )
        
        if payload.label_ids:
            self._set_labels(owner_id, note.id, payload.label_ids)
    
    def update(self, user_id: int, note_id: int, payload: NoteCreate) -> Note:
        note = self.notes.get_by_id(note_id)
        
        if not note:
            raise HTTPException(status_code=404, detail="Note not found")
        
        if not self.user_can_edit(user_id, note):
            raise HTTPException(status_code=403, detail="User does not have permission to edit this note")
        
        updates = payload.model_dump(exclude_none=True)
        label_ids = updates.pop("label_ids", None)
        
        for key, value in updates.items():
            setattr(note, key, value)
            
        note = self.notes.update(note)
        
        if label_ids is not None:
            if note.owner_id != user_id:
                raise HTTPException(status_code=403, detail="User does not have permission to update labels for this note")
            self._set_labels(user_id, note.id, label_ids)
        return note

    def delete(self, user_id: int, note_id: int) -> None:
        note = self.notes.get_by_id(note_id)
        
        if not note or note.owner_id != user_id:
            raise HTTPException(status_code=404, detail="Note not found or user does not have permission to delete this note")
        
        self.notes.delete(note)

    # helper
    def _set_labels(self, owner_id: int, note_id: int, label_ids: list[int]):
        valid_ids = self.labels.list_ids_for_owner_subset(
            note_id,
            label_ids or []
        )
        
        self.notes.replace_labels(owner_id, note_id, valid_ids)