from openpyxl import Workbook
from Clases.informe import Informe


class InformeExcel(Informe):
    """Genera y exporta informes del sistema en formato .xlsx."""

    def generar(self) -> None:
        self._filas = self._construir_filas_base()

    def exportar(self, ruta: str) -> None:
        if not self._filas:
            self.generar()

        wb = Workbook()
        ws = wb.active
        ws.title = "Informe"
        ws.append([self._titulo])
        ws.append(["Tipo", "Detalle"])

        for fila in self._filas:
            ws.append(fila)

        wb.save(ruta)