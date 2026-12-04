from sqlmodel import Session, select, delete
from app.models.label import Label, NoteLabelLink
from app.models.share import LabelShare


class LabelRepository:
    def __init__(self, session: Session):
        self.session = session

    def list_by_user(self, owner_id: int) -> list[Label]:
        statement = select(Label).where(Label.owner_id == owner_id).order_by(Label.name.asc())
        return self.session.exec(statement).all()
    
    def get_label_by_id(self, label_id: int) -> Label | None:
        return self.session.get(Label, label_id)
    
    def get_label_by_name(self, owner_id: int, name: str) -> Label | None:
        statement = select(Label).where(Label.owner_id == owner_id, Label.name == name)
        return self.session.exec(statement).first()

    def create(self, owner_id: int, name: str) -> Label:
        label = Label(name=name, owner_id=owner_id)
        self.session.add(label)
        self.session.commit()
        self.session.refresh(label)
        return label

    def delete(self, label: Label) -> None:
        statement = delete(NoteLabelLink).where(NoteLabelLink.label_id == label.id)
        self.session.exec(statement)
        self.session.delete(LabelShare).where(LabelShare.label_id == label.id)
        self.session.delete(label)
        self.session.commit()
    
    def list_ids_for_owner_subset(self, owner_id: int, label_ids: list[int]) -> list[int]:
        statement = select(Label.id).where(Label.owner_id == owner_id, Label.id.in_(set(label_ids)))
        return [row[0] for row in self.session.exec(statement).all()]
    
    def list_label_ids_for_note(self, note_id: int) -> list[int]:
        statement = select(NoteLabelLink.label_id).where(NoteLabelLink.note_id == note_id)
        return [row[0] for row in self.session.exec(statement).all()]
    
    def list_note_ids_by_label_ids(self, label_ids: list[int]) -> list[int]:
        statement = select(NoteLabelLink.note_id).where(NoteLabelLink.label_id.in_(set(label_ids)))
        return [row[0] for row in self.session.exec(statement).all()]