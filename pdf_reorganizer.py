import fitz  # PyMuPDF


def create_pdf(pdf_bytes: bytes) -> bytes:
    """
    Genera un PDF landscape (11x8.5 in) agrupando pares de páginas del PDF
    original lado a lado, sin rasterizar: usa show_pdf_page() para copiar
    el contenido vectorial directamente, manteniendo el tamaño de archivo
    cercano al original.

    Recibe los bytes del PDF de entrada y devuelve los bytes del PDF resultante,
    sin necesidad de escribir nada en el sistema de archivos.

    Medidas en puntos (1 in = 72 pt):
      Página   : 792 x 612 pt  (11" x 8.5")
      Márgenes : 21.6 pt cada lado (0.3")
      Área útil: 748.8 pt de ancho, 568.8 pt de alto
      Por página: 374.4 pt de ancho
    """
    PAGE_W = 792.0
    PAGE_H = 612.0
    MARGIN = 0.3 * 72        # 21.6 pt
    SLOT_W = (PAGE_W - 2 * MARGIN) / 2   # 374.4 pt por slot
    SLOT_H = PAGE_H - 2 * MARGIN         # 568.8 pt de alto

    src = fitz.open(stream=pdf_bytes, filetype="pdf")
    out_doc = fitz.open()
    n = len(src)

    def add_page(left_idx, right_idx=None):
        page = out_doc.new_page(width=PAGE_W, height=PAGE_H)

        rect_left = fitz.Rect(MARGIN, MARGIN, MARGIN + SLOT_W, MARGIN + SLOT_H)
        page.show_pdf_page(rect_left, src, left_idx, keep_proportion=True)

        if right_idx is not None:
            rect_right = fitz.Rect(MARGIN + SLOT_W, MARGIN, MARGIN + SLOT_W * 2, MARGIN + SLOT_H)
            page.show_pdf_page(rect_right, src, right_idx, keep_proportion=True)

    for i in range(0, n - 1, 2):
        add_page(i, i + 1)

    if n % 2:
        add_page(n - 1)

    # garbage=4: elimina objetos no referenciados; deflate=True: compresión máxima
    result = out_doc.tobytes(garbage=4, deflate=True)
    out_doc.close()
    src.close()
    return result


if __name__ == '__main__':
    with open('input.pdf', 'rb') as f:
        result = create_pdf(f.read())
    with open('output.pdf', 'wb') as f:
        f.write(result)