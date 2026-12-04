import importlib.util
import pathlib
import unittest
from unittest.mock import Mock, patch

spec = importlib.util.spec_from_file_location('aussearch', pathlib.Path(__file__).resolve().parents[1] / 'Aus' / 'aussearch.py')
aussearch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aussearch)


class FileFetchTests(unittest.TestCase):
    def test_selects_connection_by_url_scheme(self):
        for scheme, selected, other in [('http', 'HTTPConnection', 'HTTPSConnection'),
                                        ('https', 'HTTPSConnection', 'HTTPConnection')]:
            with self.subTest(scheme=scheme), patch.object(aussearch.httplib, selected) as use, patch.object(aussearch.httplib, other) as unused:
                response = Mock(status=200)
                response.read.return_value = b'<warnings/>'
                use.return_value.getresponse.return_value = response
                self.assertEqual(aussearch.FileFetch.fetch(scheme + '://example.test/warnings.xml', {'Connection': 'keep-alive'}), '<warnings/>')
                use.assert_called_once_with('example.test', timeout=10)
                unused.assert_not_called()
                use.return_value.request.assert_called_once_with('GET', '/warnings.xml', headers={'Connection': 'keep-alive'})

    def test_non_success_response_raises(self):
        with patch.object(aussearch.httplib, 'HTTPSConnection') as connection:
            connection.return_value.getresponse.return_value.status = 503
            with self.assertRaises(IOError):
                aussearch.FileFetch.fetch('https://example.test/warnings.xml', {})


if __name__ == '__main__':
    unittest.main()
