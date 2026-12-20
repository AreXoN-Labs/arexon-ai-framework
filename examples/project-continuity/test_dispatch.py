import unittest

from dispatch import DispatchService, Parcel

class DispatchTest(unittest.TestCase):
    def test_existing_quote_and_unknown(self):
        dispatch = DispatchService()
        dispatch.add(Parcel("X-1", "local", 1000))
        self.assertEqual(dispatch.quote("X-1"), 325)
        with self.assertRaises(KeyError):
            dispatch.quote("x-1")
