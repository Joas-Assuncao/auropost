"""IdeaRepository — leitura de ideas."""

from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from src.application.contracts.repository import Repository
from src.infra.database.models.legacy.idea import Idea, IdeaReferenceFile
from src.kernel.di.injectable import injectable


@injectable
class IdeaRepository(Repository):
    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_id(self, idea_id: uuid.UUID) -> Idea | None:
        return self.session.query(Idea).filter(Idea.id == idea_id).first()

    def add(self, idea: Idea) -> Idea:
        self.session.add(idea)
        self.session.flush()
        self.session.refresh(idea)
        return idea

    def refresh(self, idea: Idea) -> Idea:
        self.session.flush()
        self.session.refresh(idea)
        return idea

    def delete(self, idea: Idea) -> None:
        self.session.delete(idea)

    def list_reference_files(self, idea_id: uuid.UUID) -> list[IdeaReferenceFile]:
        return (
            self.session.query(IdeaReferenceFile)
            .filter(IdeaReferenceFile.idea_id == idea_id)
            .all()
        )

    def count_reference_files(self, idea_id: uuid.UUID) -> int:
        return (
            self.session.query(IdeaReferenceFile)
            .filter(IdeaReferenceFile.idea_id == idea_id)
            .count()
        )

    def add_reference_file(self, reference_file: IdeaReferenceFile) -> None:
        self.session.add(reference_file)
        self.session.flush()

    def list_filtered(
        self,
        workspace_id: uuid.UUID,
        status: str | None = None,
        priority: str | None = None,
        channel: str | None = None,
        search: str | None = None,
    ) -> list[Idea]:
        query = self.session.query(Idea).filter(Idea.workspace_id == workspace_id)
        if status is not None:
            query = query.filter(Idea.status == status)
        if priority is not None:
            query = query.filter(Idea.priority == priority)
        if channel is not None:
            query = query.filter(Idea.channel_suggestions.any(channel))
        if search is not None:
            pattern = f"%{search}%"
            query = query.filter(Idea.title.ilike(pattern) | Idea.description.ilike(pattern))
        return query.order_by(Idea.created_at.desc()).all()
