#Autor: David Ballesteros

from abc import ABC, abstractmethod

class ProductRepository(ABC):

    @abstractmethod
    def get_by_categoria(self, categoria):
        pass

    @abstractmethod
    def get_recomendados(self, tipo_piel, limite=None):
        pass

    @abstractmethod
    def get_disponibles(self):
        pass

    @abstractmethod
    def get_all(self):
        pass