#Autor: David Ballesteros

from abc import ABC, abstractmethod

class ProcesadorPago(ABC):
    @abstractmethod
    def procesar(self, order, datos_pago=None):
        pass

# Si se llegan a implementar mas cosas para los pagos aqui esta el archivo...