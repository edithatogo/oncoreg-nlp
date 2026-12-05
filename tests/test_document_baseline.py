"""Fixed fictional document control cases, no clinical files."""
import unittest

from scripts.document_baseline import PAGES, fixture_pdf, check_pages


class DocumentBaselineTests(unittest.TestCase):
    def test_fixture_reproducible_and_pdf_offsets_exact(self):
        raw = fixture_pdf()
        self.assertEqual(raw, fixture_pdf())
        self.assertTrue(raw.startswith(b'%PDF-1.4\n'))
        offset = int(raw.split(b'startxref\n')[1].splitlines()[0])
        self.assertTrue(raw[offset:].startswith(b'xref\n'))
        self.assertEqual(raw.count(b'/Type /Page '), len(PAGES))

    def test_page_loss_order_and_content_drift_fail_closed(self):
        check_pages(list(PAGES))
        for pages in (PAGES[:1], PAGES[::-1], ('', PAGES[1]),
                      (PAGES[0], PAGES[1] + '\nExtra text')):
            with self.subTest(pages=pages), self.assertRaises(ValueError):
                check_pages(pages)

    def test_only_whitespace_normalisation_is_permitted(self):
        check_pages([page.replace(' ', '  ') + '\n' for page in PAGES])
        with self.assertRaises(ValueError):
            check_pages([page.lower() for page in PAGES])
