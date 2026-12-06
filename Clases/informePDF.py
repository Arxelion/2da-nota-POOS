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
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        titulo_limpio = self._titulo.encode("latin-1", "replace").decode("latin-1")
        pdf.set_font("Helvetica", "B", 14)
        pdf.cell(pdf.epw, 10, titulo_limpio, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        pdf.set_font("Helvetica", "", 10)

        for categoria, detalle in self._filas:
            # Reemplaza caracteres fuera de Latin-1 para evitar errores de fuente en Helvetica
            texto = f"[{categoria}] {detalle}".encode("latin-1", "replace").decode("latin-1")
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(pdf.epw, 7, texto, new_x="LMARGIN", new_y="NEXT")

        pdf.output(ruta)