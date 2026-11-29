import io
import unittest

from docx import Document
from hwpx import HwpxDocument

from spec_document import export_hwpx, extract_document, split_products


class SpecDocumentTest(unittest.TestCase):
    def test_hwpx_round_trip_preserves_product_boundaries_and_numbers(self):
        source = (
            "상품명: 샘플 재킷\n소재: 면 70%, 나일론 30%\n실측: 가슴둘레 108cm\n"
            "상품명: 샘플 팬츠\n실측: 총장 98cm"
        )
        hwpx = export_hwpx(source)
        self.assertEqual(len(HwpxDocument.open(hwpx).paragraphs), 5)
        products = split_products(extract_document("test.hwpx", hwpx))
        self.assertEqual(len(products), 2)
        self.assertEqual(products[0]["material"], "면 70%, 나일론 30%")
        self.assertEqual(products[0]["measurements"], "가슴둘레 108cm")
        self.assertEqual(products[1]["measurements"], "총장 98cm")

    def test_docx_table_labels(self):
        document = Document()
        document.add_paragraph("상품명: 샘플 팬츠")
        table = document.add_table(rows=2, cols=2)
        table.cell(0, 0).text = "소재 혼용률"
        table.cell(0, 1).text = "면 100%"
        table.cell(1, 0).text = "실측 사이즈"
        table.cell(1, 1).text = "총장 98cm"
        content = io.BytesIO()
        document.save(content)
        self.assertEqual(
            split_products(extract_document("sample.docx", content.getvalue())),
            [{"product_name": "샘플 팬츠", "material": "면 100%", "measurements": "총장 98cm"}],
        )
