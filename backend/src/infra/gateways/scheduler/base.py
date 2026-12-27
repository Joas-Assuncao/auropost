from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from datetime import datetime


class SchedulerPort(ABC):
    @abstractmethod
    def create_schedule(
        self,
        publication_id: uuid.UUID,
        platform: str,
        scheduled_at: datetime,
    ) -> None: ...

    @abstractmethod
    def delete_schedule(self, publication_id: uuid.UUID) -> None: ...

    @abstractmethod
    def create_reminder(
        self,
        publication_id: uuid.UUID,
        kind: str,
        fire_at: datetime,
    ) -> None: ...

    @abstractmethod
    def delete_reminders(self, publication_id: uuid.UUID) -> None: ...
