import io
import os
import base64
from flask import Flask, render_template, request, send_file, flash, redirect, url_for, jsonify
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
    data = request.get_json(silent=True)

    if not data or not data.get('file'):
        return jsonify({'error': 'No se seleccionó ningún archivo.'}), 400

    filename = data.get('filename', 'archivo.pdf')

    if not allowed_file(filename):
        return jsonify({'error': 'Solo se permiten archivos en formato PDF.'}), 400

    try:
        pdf_bytes = base64.b64decode(data['file'])
        result_bytes = create_pdf(pdf_bytes)

        safe_filename = secure_filename(filename)
        original_name = os.path.splitext(safe_filename)[0]
        download_name = f"{original_name}_convertido.pdf"

        buffer = io.BytesIO(result_bytes)
        buffer.seek(0)

        return send_file(
            buffer,
            as_attachment=True,
            download_name=download_name,
            mimetype='application/pdf'
        )
    except Exception as e:
        return jsonify({'error': f'Error al procesar el archivo: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)