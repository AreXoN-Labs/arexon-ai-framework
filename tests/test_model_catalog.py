"""Native observed model catalog normalization; no model invocation claims."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from arexon.cli.models import ModelCatalogError, normalize, page, select


def native(slug='provider/future-9000', **changes):
    row = dict(slug=slug, display_name='Future model',
               supported_reasoning_levels=[{'effort': 'adaptive-plus', 'description': 'Native option'}],
               input_modalities=['text', 'image'], visibility='list', supported_in_api=False,
               default_reasoning_level='adaptive-plus', context_window=250000)
    row.update(changes)
    return row


class ModelCatalogTests(unittest.TestCase):
    def test_future_ids_and_native_reasoning_are_preserved(self):
        catalog = normalize([native()])
        selected = select(catalog, model_id='provider/future-9000', reasoning='adaptive-plus')
        self.assertEqual(selected['model'], 'provider/future-9000')
        self.assertEqual(selected['reasoning'], 'adaptive-plus')
        self.assertEqual(selected['invocation'], 'NOT_RUN')
        self.assertFalse(selected['capabilities']['api'])
        self.assertEqual(catalog[0]['reasoning_levels'][0]['description'], 'Native option')
        with self.assertRaises(ModelCatalogError):
            select(catalog, model_id='provider/future-9000', reasoning='high')

    def test_default_inherits_model_and_reasoning_without_claiming_support(self):
        selected = select(normalize([native()]))
        self.assertEqual(selected['mode'], 'INHERIT_CURRENT')
        self.assertIsNone(selected['model'])
        self.assertIsNone(selected['reasoning'])
        with self.assertRaises(ModelCatalogError):
            select(normalize([native()]), reasoning='adaptive-plus')
        with self.assertRaises(ModelCatalogError):
            select(normalize([native()]), required_capabilities=('input:image',))

    def test_listing_does_not_require_api_access_and_unknown_is_not_supported(self):
        catalog = normalize([native()])
        self.assertEqual(select(catalog, model_id=catalog[0]['id'], required_capabilities=('input:image',))['mode'], 'EXPLICIT')
        for capabilities, code in [(('api',), 'CAPABILITY_UNAVAILABLE'), (('input:audio',), 'CAPABILITY_UNAVAILABLE'), (('tools',), 'CAPABILITY_UNKNOWN')]:
            with self.assertRaises(ModelCatalogError) as caught:
                select(catalog, model_id=catalog[0]['id'], required_capabilities=capabilities)
            self.assertEqual(caught.exception.code, code)

    def test_hidden_absent_or_unknown_visibility_are_not_selected(self):
        for visibility in ('hide', 'new-future-visibility', None):
            catalog = normalize([native(visibility=visibility)])
            with self.assertRaises(ModelCatalogError):
                select(catalog, model_id=catalog[0]['id'])
        with self.assertRaises(ModelCatalogError):
            select(normalize([native()]), model_id='not-observed')

    def test_missing_fields_remain_unknown(self):
        model = normalize([dict(slug='future')])[0]
        self.assertIsNone(model['context_window'])
        self.assertIsNone(model['capabilities']['api'])
        self.assertIsNone(model['capabilities']['reasoning'])
        self.assertIsNone(model['input_modalities'])
        self.assertIsNone(model['reasoning_levels'])
        self.assertEqual(model['discovery'], 'UNKNOWN')
        catalog = normalize([native(input_modalities=None, supported_reasoning_levels=None, default_reasoning_level=None)])
        with self.assertRaises(ModelCatalogError) as caught:
            select(catalog, model_id=catalog[0]['id'], required_capabilities=('input:text',))
        self.assertEqual(caught.exception.code, 'CAPABILITY_UNKNOWN')

    def test_pagination_is_deterministic_bounded_and_detached(self):
        catalog = normalize([native('z'), native('a'), native('b')])
        first = page(catalog, offset=0, limit=2)
        self.assertEqual([row['id'] for row in first['models']], ['a', 'b'])
        self.assertEqual(first['next_offset'], 2)
        self.assertIsNone(page(catalog, offset=2, limit=2)['next_offset'])
        self.assertEqual(page(catalog, offset=3)['models'], [])
        first['models'][0]['capabilities']['api'] = True
        self.assertFalse(catalog[0]['capabilities']['api'])
        for offset, limit in ((-1, 2), (True, 2), (0, 0), (0, 101), (4, 1)):
            with self.assertRaises(ModelCatalogError):
                page(catalog, offset=offset, limit=limit)

    def test_invalid_or_ambiguous_native_records_rejected(self):
        rows = [None, {}, {'slug': ''}, native(context_window=True), native(supported_in_api='yes'),
                native(input_modalities=['text', 'text']), native(default_reasoning_level='unlisted'),
                native(supported_reasoning_levels=[{'effort': 'x', 'description': 'x'}, {'effort': 'x', 'description': 'x'}])]
        for row in rows:
            with self.subTest(row=row), self.assertRaises(ModelCatalogError):
                normalize([row])
        with self.assertRaises(ModelCatalogError):
            normalize([native(), native()])
        with self.assertRaises(ModelCatalogError):
            normalize([native(str(i)) for i in range(2049)])

    def test_input_and_returned_selection_do_not_share_mutable_records(self):
        row = native()
        catalog = normalize([row])
        row['supported_reasoning_levels'][0]['effort'] = 'changed'
        self.assertEqual(catalog[0]['reasoning_levels'][0]['effort'], 'adaptive-plus')
        selected = select(catalog, model_id=catalog[0]['id'])
        self.assertIsNone(selected['reasoning'])  # Leave effort selection to current client defaults.
        selected['capabilities']['api'] = True
        self.assertFalse(catalog[0]['capabilities']['api'])


if __name__ == '__main__':
    unittest.main()
