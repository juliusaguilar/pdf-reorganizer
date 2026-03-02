import io
import os
from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from pdf_reorganizer import create_pdf
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', '31b2518d62747ac1295bcc5d4c207b061354098b6171a147c605b80654d380e0')


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/convert', methods=['POST'])
def convert():
    if 'file' not in request.files:
        flash('No se seleccionó ningún archivo.', 'error')
        return redirect(url_for('index'))

    file = request.files['file']

    if not file.filename:
        flash('No se seleccionó ningún archivo.', 'error')
        return redirect(url_for('index'))

    if not allowed_file(file.filename):
        flash('Solo se permiten archivos en formato PDF.', 'error')
        return redirect(url_for('index'))

    try:
        pdf_bytes = file.read()
        result_bytes = create_pdf(pdf_bytes)

        safe_filename = secure_filename(file.filename)
        original_name = os.path.splitext(safe_filename)[0]
        download_name = f"{original_name}_convertido.pdf"

        buffer = io.BytesIO(result_bytes)
        buffer.seek(0)

        response = send_file(
            buffer,
            as_attachment=True,
            download_name=download_name,
            mimetype='application/pdf'
        )
        response.set_cookie('fileDownload', 'true', max_age=60, samesite='Lax')
        return response
    except Exception as e:
        flash(f'Error al procesar el archivo: {str(e)}', 'error')
        return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True, port=5000)