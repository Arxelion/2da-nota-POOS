from fpdf import FPDF
from Clases.informe import Informe


class InformePDF(Informe):
    """Genera y exporta informes del sistema en formato .pdf."""

    def generar(self) -> None:
        self._filas = self._construir_filas_base()

    def exportar(self, ruta: str) -> None:
        if not self._filas:
            self.generar()

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(0, 10, self._titulo, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)

        for categoria, detalle in self._filas:
            # Reemplaza caracteres fuera de Latin-1 para evitar errores de fuente en Helvetica
            texto = f"[{categoria}] {detalle}".encode("latin-1", "replace").decode("latin-1")
            pdf.multi_cell(0, 7, texto)

        pdf.output(ruta)