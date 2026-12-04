

from http.client import HTTPException

from sentry_sdk.session import Session

from app.models.label import Label, LabelCreate
from app.repositories.label_repository import LabelRepository


class LabelService:
    def __init__(self, session: Session):
        self.repo = LabelRepository(session)
        
    def list(self, owner_id: int) -> list[Label]:
        return self.repo.list_by_user(owner_id = owner_id)
    
    def create(self, owner_id: int, payload: LabelCreate) -> Label:
        if self.repo.get_label_by_name(owner_id = owner_id, name = payload.name):
            raise ValueError("Label with this name already exists for the user.")
        
        return self.repo.create(owner_id, payload.name)
    
    def delete(self, owner_id: int, label_id: int) -> None:
        label = self.repo.get_label_by_id(label_id)
        if not label or label.owner_id != owner_id:
            raise HTTPException(status_code=404, detail="Label not found or user does not have permission to delete this label")
        
        self.repo.delete(label)