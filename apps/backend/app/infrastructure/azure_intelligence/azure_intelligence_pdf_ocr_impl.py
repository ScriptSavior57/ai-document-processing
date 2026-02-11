import json
import os
from datetime import datetime

from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential

from app.core.config import DocumentIntelligence
from app.core.settings import get_config


class AzureIntelligencePDFOCRImpl:
    """Implementation of OCR Processor using Azure Form Recognizer."""

    def __init__(self, endpoint: str, key: str):
        self.endpoint = endpoint
        self.key = key
        self.client = DocumentAnalysisClient(
            endpoint=endpoint, credential=AzureKeyCredential(key)
        )

    def analyze_document(self, document_path: str):
        """Analyze a document and extract text using Azure Form Recognizer."""
        os.makedirs("logs", exist_ok=True)
        os.makedirs("json", exist_ok=True)

        file_name = os.path.splitext(os.path.basename(document_path))[0]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = f"logs/analyze_read_{timestamp}_{file_name}.log"
        json_file = f"json/analyze_read_{timestamp}_{file_name}.json"

        document_path = f"./data/pdf/test/sample/{file_name}.pdf"

        with open(document_path, "rb") as f:
            poller = self.client.begin_analyze_document("prebuilt-read", document=f)
        result = poller.result()

        json_data = self.save_results(result, log_file, json_file)

        print(f"Analysis results saved:\n- Log: {log_file}\n- JSON: {json_file}")

        return json_data

    def save_results(self, result, log_file: str, json_file: str):
        """Save OCR results to a log file and a JSON file."""

        def format_bounding_box(bounding_box):
            return (
                "N/A"
                if not bounding_box
                else ", ".join(["[{}, {}]".format(p.x, p.y) for p in bounding_box])
            )

        with open(log_file, "w", encoding="utf-8") as log:
            log.write(f"Document content: {result.content}\n")
            for style in result.styles:
                log.write(
                    f"Document contains {'handwritten' if style.is_handwritten else 'no handwritten'} content\n"
                )

            for page in result.pages:
                log.write(f"---- Page #{page.page_number} ----\n")
                log.write(f"Size: {page.width} x {page.height} ({page.unit})\n")
                for line in page.lines:
                    log.write(
                        f"Text: '{line.content}' | BBox: '{format_bounding_box(line.polygon)}'\n"
                    )
                for word in page.words:
                    log.write(
                        f"Word: '{word.content}' | Confidence: {word.confidence}\n"
                    )

        json_data = {
            "content": result.content,
            "pages": [
                {
                    "page_number": page.page_number,
                    "width": page.width,
                    "height": page.height,
                    "unit": page.unit,
                    "lines": [
                        {
                            "content": line.content,
                            "bounding_box": format_bounding_box(line.polygon),
                        }
                        for line in page.lines
                    ],
                    "words": [
                        {"content": word.content, "confidence": word.confidence}
                        for word in page.words
                    ],
                }
                for page in result.pages
            ],
            "styles": [
                {"is_handwritten": style.is_handwritten} for style in result.styles
            ],
        }

        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)

        return json_data


if __name__ == "__main__":
    config: DocumentIntelligence = get_config().documentIngelligence
    processor = AzureIntelligencePDFOCRImpl(config.endpoint, config.key)
    document_path = "./data/pdf/test/sample/a4_0014.pdf"
    processor.analyze_document(document_path)
