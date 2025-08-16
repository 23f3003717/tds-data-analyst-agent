from typing import List
from fastapi import UploadFile
from abc import ABC, abstractmethod

class TaskHandler(ABC):
    @abstractmethod
    async def run(self, qtext: str, files: List[UploadFile]):
        ...
