from abc import ABC, abstractmethod


class BaseRepository(ABC):
    """Abstract base class untuk seluruh repository database."""

    def __init__(self, db_manager):
        self._db = db_manager

    @abstractmethod
    def create(self, entity):
        pass

    @abstractmethod
    def get_by_id(self, entity_id):
        pass

    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def update(self, entity):
        pass

    @abstractmethod
    def delete(self, entity_id):
        pass
