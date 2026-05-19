#Autor: Helen Sanabria
#Refactor/DIP: David Ballesteros

def obtener_tipo_piel_usuario(request):
    if request.user.is_authenticated:
        try:
            tipo = request.user.perfil.tipo_piel
            return tipo if tipo else None
        except Exception:
            return None
    return None


class CatalogoService:

    def __init__(self, product_repository):
        self.product_repository = product_repository

    def obtener_skincare(self):
        return self.product_repository.get_by_categoria('skincare')

    def obtener_maquillaje(self):
        return self.product_repository.get_by_categoria('maquillaje')

    def obtener_recomendados(self, tipo_piel, limite=4):
        return self.product_repository.get_recomendados(tipo_piel, limite)

    def obtener_recomendados_catalogo(self, tipo_piel):
        return self.product_repository.get_recomendados(tipo_piel)

    def obtener_productos_disponibles(self):
        return self.product_repository.get_disponibles()

    def obtener_productos_todos(self):
        return self.product_repository.get_todos()