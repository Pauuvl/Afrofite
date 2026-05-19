# Autor: David Ballesteros

from abc import ABC, abstractmethod

class AdminRepository(ABC):

    @abstractmethod
    def contar_pedidos(self):
        pass

    @abstractmethod
    def calcular_ingresos(self):
        pass

    @abstractmethod
    def estadisticas_productos(self):
        pass

    @abstractmethod
    def contar_mensajes_nuevos(self):
        pass

    @abstractmethod
    def pedidos_recientes(self):
        pass

    @abstractmethod
    def obtener_pedidos(self, estado=None):
        pass

    @abstractmethod
    def obtener_mensajes(self, solo_nuevos=False):
        pass