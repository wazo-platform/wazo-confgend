# Copyright 2015-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later


import unittest
from unittest.mock import patch

from wazo_confgend.generators.tests.util import assert_config_equal
from wazo_confgend.plugins.features_conf import FeaturesConfGenerator


class TestFeaturesConf(unittest.TestCase):
    def setUp(self):
        patcher = patch('xivo_dao.asterisk_conf_dao.find_features_settings')
        self.find_features_settings = patcher.start()
        self.addCleanup(patcher.stop)
        self.generator = FeaturesConfGenerator({})

    def test_generate_again_after_a_change(self):
        settings = {
            'general_options': [],
            'featuremap_options': [('blindxfer', '*1')],
            'applicationmap_options': [],
        }
        self.find_features_settings.return_value = settings
        self.generator.generate()
        self.find_features_settings.return_value = {
            **settings,
            'featuremap_options': [('blindxfer', '*5')],
        }

        assert_config_equal(
            self.generator.generate(),
            '''
            [general]

            [featuremap]
            blindxfer = *5

            [applicationmap]
        ''',
        )

    def test_minimal_settings(self):
        self.find_features_settings.return_value = {
            'general_options': [],
            'featuremap_options': [],
            'applicationmap_options': [],
        }

        features_conf = self.generator.generate()

        assert_config_equal(
            features_conf,
            '''
            [general]

            [featuremap]

            [applicationmap]
        ''',
        )

    def test_settings(self):
        self.find_features_settings.return_value = {
            'general_options': [('pickupexten', '*8')],
            'featuremap_options': [('blindxfer', '*1')],
            'applicationmap_options': [('toto', '*1')],
        }

        features_conf = self.generator.generate()

        assert_config_equal(
            features_conf,
            '''
            [general]
            pickupexten = *8

            [featuremap]
            blindxfer = *1

            [applicationmap]
            toto = *1
        ''',
        )
