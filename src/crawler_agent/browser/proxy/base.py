from abc import ABC, abstractmethod
from typing import Dict


class ProxySolver(ABC):
    @abstractmethod
    def get_proxy(self) -> Dict[str, str]:
        pass
