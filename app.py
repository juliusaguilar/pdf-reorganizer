import os
import uuid
import shutil
from flask import Flask, render_template, request, send_file, flash, redirect, url_for, after_this_request
from pdf_reorganizer import create_pdf

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', '31b2518d62747ac1295bcc5d4c207b061354098b6171a147c605b80654d380e0')

UPLOAD_FOLDER = '/tmp/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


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

    if file.filename == '':
        flash('No se seleccionó ningún archivo.', 'error')
        return redirect(url_for('index'))

    if not allowed_file(file.filename):
        flash('Solo se permiten archivos en formato PDF.', 'error')
        return redirect(url_for('index'))

    # Directorio de trabajo único por solicitud
    job_id = str(uuid.uuid4())
    job_dir = os.path.join(UPLOAD_FOLDER, job_id)
    os.makedirs(job_dir, exist_ok=True)

    pdf_path = os.path.join(job_dir, 'input.pdf')
    output_pdf = os.path.join(job_dir, 'output.pdf')

    try:
        file.save(pdf_path)
        create_pdf(pdf_path, output_pdf=output_pdf)

        original_name = os.path.splitext(file.filename)[0]
        download_name = f"{original_name}_convertido.pdf"

        @after_this_request
        def cleanup(response):
            shutil.rmtree(job_dir, ignore_errors=True)
            return response

        response = send_file(
            output_pdf,
            as_attachment=True,
            download_name=download_name,
            mimetype='application/pdf'
        )
        response.set_cookie('fileDownload', 'true', max_age=60, samesite='Lax')
        return response
    except Exception as e:
        shutil.rmtree(job_dir, ignore_errors=True)
        flash(f'Error al procesar el archivo: {str(e)}', 'error')
        return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True, port=5000)