class AdminService:

    def __init__(self, repo):
        self.repo = repo

    def dashboard_data(self):
        total_pedidos = self.repo.contar_pedidos()
        ingresos = self.repo.calcular_ingresos()
        total_productos, agotados = self.repo.estadisticas_productos()
        mensajes_nuevos = self.repo.contar_mensajes_nuevos()
        pedidos_recientes = self.repo.pedidos_recientes()

        return {
            'total_pedidos': total_pedidos,
            'ingresos': ingresos,
            'total_productos': total_productos,
            'agotados': agotados,
            'mensajes_nuevos': mensajes_nuevos,
            'pedidos_recientes': pedidos_recientes,
        }

    def listar_pedidos(self, estado):
        return self.repo.obtener_pedidos(estado)

    def listar_mensajes(self, solo_nuevos):
        return self.repo.obtener_mensajes(solo_nuevos)