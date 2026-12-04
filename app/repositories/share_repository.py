from sqlmodel import Session, select, delete
from app.models.share import LabelShare, NoteShare


class ShareRepository:
    def __init__(self, session: Session):
        self.session = session

    def upsert_note_share(self, note_id: int, user_id: int, role: str) -> NoteShare:
        share = self.session.exec(
            select(NoteShare).where(
                NoteShare.note_id == note_id,
                NoteShare.user_id == user_id
            )
        ).first()
        
        if share:
            share.role = role
            self.session.add(share)
            self.session.commit()
            self.session.refresh(share)
            return share
        
        share = NoteShare(note_id=note_id, user_id=user_id, role=role)
        self.session.add(share)
        self.session.commit()
        self.session.refresh(share)
        return share
    
    def remove_note_share(self, note_id: int, user_id: int) -> None:
        self.session.exec(
            delete(NoteShare).where(NoteShare.note_id == note_id, NoteShare.user_id == user_id))
        
        self.session.commit()
        
    def upsert_label_share(self, label_id: int, user_id: int, role: str) -> LabelShare:
        share = self.session.exec(
            select(LabelShare).where(
                LabelShare.label_id == label_id,
                LabelShare.user_id == user_id
            )
        ).first()
        
        if share:
            share.role = role
            self.session.add(share)
            self.session.commit()
            self.session.refresh(share)
            return share
        
        share = LabelShare(label_id=label_id, user_id=user_id, role=role)
        self.session.add(share)
        self.session.commit()
        self.session.refresh(share)
        return share
    
    def remove_label_share(self, label_id: int, user_id: int) -> None:
        self.session.exec(
            delete(LabelShare).where(LabelShare.label_id == label_id, LabelShare.user_id == user_id))
        
        self.session.commit()
        
    def has_note_share(self, note_id: int, user_id: int, role: str = None) -> bool:
        share = select(NoteShare).where(
            NoteShare.note_id == note_id,
            NoteShare.user_id == user_id
        )
        
        if role is not None:
            share = share.where(NoteShare.role == role)
        
        return self.session.exec(share).first() is not None
    
    def has_any_label_share(self, label_ids: list[int], user_id: int, role: str = None) -> bool:
        share = select(LabelShare).where(
            LabelShare.label_id.in_(label_ids),
            LabelShare.user_id == user_id
        )
        
        if role is not None:
            share = share.where(LabelShare.role == role)
        
        return self.session.exec(share).first() is not None
    
    def list_note_ids_shared_directly(self, user_id: int) -> list[int]:
        shares = self.session.exec(
            select(NoteShare.note_id).where(NoteShare.user_id == user_id)
        ).all()
        
        return [share[0] for share in shares]
    
    def list_label_ids_shared_directly(self, user_id: int) -> list[int]:
        shares = self.session.exec(
            select(LabelShare.label_id).where(LabelShare.user_id == user_id)
        ).all()
        
        return [share[0] for share in shares]