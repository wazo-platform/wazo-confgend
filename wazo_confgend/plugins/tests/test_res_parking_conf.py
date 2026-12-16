# Copyright 2015-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later


import unittest
from unittest.mock import Mock, patch

from hamcrest import assert_that, contains_string

from wazo_confgend.generators.tests.util import assert_config_equal

from ..res_parking_conf import ResParkingConfGenerator


class TestResParkingConfGenerator(unittest.TestCase):
    def setUp(self):
        patcher = patch('xivo_dao.resources.parking_lot.dao.find_all_by')
        self.find_all_by = patcher.start()
        self.addCleanup(patcher.stop)
        self.generator = ResParkingConfGenerator({})

    def test_no_settings(self):
        self.find_all_by.return_value = []

        assert_config_equal(
            self.generator.generate(),
            '''
            [default]
            context = wazo-disabled
            ''',
        )

    def test_generate_again_after_a_change(self):
        self.find_all_by.return_value = []
        self.generator.generate()
        self.find_all_by.return_value = [
            Mock(id=1, extensions=[Mock(exten='800', context='default')])
        ]

        result = self.generator.generate()

        assert_that(result, contains_string('[parkinglot-1]'))

    def test_parking_lots(self):
        self.find_all_by.return_value = [
            Mock(
                id=1,
                slots_start='801',
                slots_end='850',
                extensions=[Mock(exten='800', context='default')],
                music_on_hold='music_class',
                timeout=60,
            )
        ]

        assert_config_equal(
            self.generator.generate(),
            '''
            [default]
            context = wazo-disabled

            [parkinglot-1]
            parkext = 800
            context = default
            parkedmusicclass = music_class
            parkpos = 801-850
            parkingtime = 60
            findslot = next
            parkext_exclusive = yes
            parkinghints = yes
            comebacktoorigin = yes
            parkedplay = caller
            parkedcalltransfers = no
            parkedcallreparking = no
            parkedcallhangup = no
            parkedcallrecording = no
        ''',
        )

    def test_parking_lots_with_none_values(self):
        self.find_all_by.return_value = [
            Mock(
                id=1,
                slots_start='801',
                slots_end='850',
                extensions=[Mock(exten='800', context='default')],
                music_on_hold=None,
                timeout=None,
            )
        ]

        assert_config_equal(
            self.generator.generate(),
            '''
            [default]
            context = wazo-disabled

            [parkinglot-1]
            parkext = 800
            context = default
            parkedmusicclass =
            parkpos = 801-850
            parkingtime = 0
            findslot = next
            parkext_exclusive = yes
            parkinghints = yes
            comebacktoorigin = yes
            parkedplay = caller
            parkedcalltransfers = no
            parkedcallreparking = no
            parkedcallhangup = no
            parkedcallrecording = no
        ''',
        )
