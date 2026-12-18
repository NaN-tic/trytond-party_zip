import unittest

from proteus import Model
from proteus.pyson import PYSONDecoder
from trytond.tests.test_tryton import drop_db
from trytond.tests.tools import activate_modules


class TestPartyAddress(unittest.TestCase):

    def setUp(self):
        drop_db()
        super().setUp()

    def tearDown(self):
        drop_db()
        super().tearDown()

    def test(self):
        activate_modules('party_zip')
        Country = Model.get('country.country')
        Subdivision = Model.get('country.subdivision')
        PostalCode = Model.get('country.postal_code')
        Party = Model.get('party.party')
        Address = Model.get('party.address')

        spain = Country(name='Spain', code='ES')
        france = Country(name='France', code='FR')
        Country.save([spain, france])
        province = Subdivision(country=spain, name='Barcelona', type='province')
        community = Subdivision(
            country=spain, name='Catalonia', type='autonomous community')
        Subdivision.save([province, community])
        local = PostalCode(country=spain, subdivision=province,
            postal_code='08001', city='Barcelona')
        regional = PostalCode(country=spain, subdivision=community,
            postal_code='08001', city='Barcelona')
        paris = PostalCode(country=france, postal_code='75001', city='Paris')
        PostalCode.save([local, regional, paris])

        party = Party(name='Customer')
        party.save()
        address = Address(party=party)
        self.assertIsNone(address.country)
        domain = address._fields['location']['domain']
        self.assertCountEqual(
            PostalCode.find(PYSONDecoder(address._get_eval()).decode(domain)),
            [local, paris])
        self.assertTrue(local.valid_for_address)
        self.assertTrue(paris.valid_for_address)
        self.assertFalse(regional.valid_for_address)
        self.assertEqual(
            PostalCode.find([('valid_for_address', '=', False)]), [regional])

        address.location = local
        self.assertEqual(address.country, spain)
        address.save()
        self.assertEqual(address.subdivision, province)
        self.assertEqual(address.postal_code, '08001')
        self.assertEqual(address.city, 'Barcelona')

        address.location = None
        self.assertEqual(
            PostalCode.find(PYSONDecoder(address._get_eval()).decode(domain)),
            [local])

        address.location = regional
        address.save()
        self.assertIsNone(address.location)
        self.assertIsNone(address.subdivision)
        self.assertEqual(address.postal_code, '08001')
        self.assertEqual(address.city, 'Barcelona')
