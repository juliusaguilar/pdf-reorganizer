# PDF Reorganizer

A Flask web application that reorganizes PDF pages by pairing them side by side on landscape pages (2-up layout). Upload a PDF, and the app returns a new PDF with each pair of consecutive pages merged into a single landscape page.

## Features

- Drag-and-drop PDF upload
- 2-up page layout (pairs pages side by side on 11×8.5" landscape)
- Processed files downloaded directly in the browser
- Serverless-ready — deployed on Vercel

## Tech Stack

- [Flask](https://flask.palletsprojects.com/) — web framework
- [PyMuPDF](https://pymupdf.readthedocs.io/) — PDF manipulation (vector rendering, no rasterization)

## Project Structure

```
app.py                # Flask routes and app entry point
pdf_reorganizer.py    # PDF processing logic (create_pdf)
requirements.txt      # Python dependencies
vercel.json           # Vercel deployment configuration
templates/
  index.html          # Upload UI with drag-and-drop
uploads/              # Temporary directory (ignored by git)
```

## Local Development

### Prerequisites

- Python 3.10+
- `pip`

### Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Run

```bash
python app.py
```

App available at `http://localhost:5000`.

## Deploy to Vercel

### 1. Create the secret key

```bash
vercel secrets add flask-secret-key "your_secret_key_here"
```

### 2. Deploy

```bash
npm i -g vercel   # install CLI if needed
vercel            # first deploy (interactive setup)
vercel --prod     # promote to production
```

### Environment Variables

| Variable | Description |
|---|---|
| `FLASK_SECRET_KEY` | Secret key used by Flask to sign session cookies (required in production) |

Set it in the Vercel dashboard under **Project → Settings → Environment Variables**, or via the CLI as shown above.

## Notes

- Uploaded files and generated PDFs are stored in `/tmp` (ephemeral, cleaned up automatically after each request).
- Vercel Hobby plan has a **10-second** function timeout — very large PDFs may be affected.
