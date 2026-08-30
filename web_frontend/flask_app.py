from flask import Flask, render_template, request, jsonify
from app.services.compliance_orchestrator import ComplianceOrchestrator
from app.services.document_processor import DocumentProcessor
import tempfile
import os
import traceback
from pathlib import Path


def create_app():
    app = Flask(__name__, template_folder=str(Path(__file__).parent / "templates"), static_folder=str(Path(__file__).parent / "static"))
    orchestrator = ComplianceOrchestrator()

    @app.route('/', methods=['GET'])
    def index():
        return render_template('index.html')

    @app.route('/analyze', methods=['POST'])
    def analyze():
        try:
            # Collect text inputs
            rfp_text = request.form.get('rfp_text', '').strip()
            vendor_text = request.form.get('vendor_text', '').strip()

            # Handle uploaded files (rfp_file, vendor_file)
            uploaded_rfp = request.files.get('rfp_file')
            uploaded_vendor = request.files.get('vendor_file')

            def _extract_from_upload(uploaded):
                if not uploaded or uploaded.filename == '':
                    return None
                ext = Path(uploaded.filename).suffix.lower()
                if ext not in ['.pdf', '.docx', '.txt']:
                    return None
                with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
                    uploaded.save(tmp.name)
                    tmp_path = tmp.name
                try:
                    return DocumentProcessor.process_document(tmp_path)
                except Exception as e:
                    print(f"Error processing uploaded file: {e}")
                    return None
                finally:
                    try:
                        os.unlink(tmp_path)
                    except Exception:
                        pass

            if uploaded_rfp:
                extracted = _extract_from_upload(uploaded_rfp)
                if extracted:
                    rfp_text = extracted
                elif not rfp_text:
                    return render_template('index.html', error='Failed to extract text from RFP file. Please try again or paste text directly.')

            if uploaded_vendor:
                extracted = _extract_from_upload(uploaded_vendor)
                if extracted:
                    vendor_text = extracted
                elif not vendor_text:
                    return render_template('index.html', error='Failed to extract text from vendor file. Please try again or paste text directly.')

            if not rfp_text:
                return render_template('index.html', error='Please provide RFP text or upload an RFP file.')
            if not vendor_text:
                return render_template('index.html', error='Please provide vendor text or upload a vendor file.')

            # Run analysis
            result = orchestrator.analyze(rfp_text, vendor_text)
            
            if result.get('summary', {}).get('error'):
                return render_template('index.html', error=result['summary']['error'], rfp_text=rfp_text, vendor_text=vendor_text)

            return render_template('index.html', result=result, rfp_text=rfp_text, vendor_text=vendor_text)
        except Exception as e:
            error_msg = f"An error occurred during analysis: {str(e)}"
            print(f"Error in analyze endpoint: {traceback.format_exc()}")
            return render_template('index.html', error=error_msg, rfp_text=request.form.get('rfp_text', ''), vendor_text=request.form.get('vendor_text', ''))
    
    @app.errorhandler(500)
    def internal_error(error):
        return render_template('index.html', error='An internal server error occurred. Please try again.'), 500
    
    @app.errorhandler(404)
    def not_found(error):
        return render_template('index.html', error='Page not found.'), 404

    return app


if __name__ == '__main__':
    create_app().run(host='127.0.0.1', port=8080)
