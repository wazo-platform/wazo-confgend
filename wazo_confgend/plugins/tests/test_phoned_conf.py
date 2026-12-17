# Copyright 2015-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later


import unittest
from unittest.mock import patch

import yaml
from hamcrest import assert_that, equal_to

from ..phoned_conf import PhonedConfGenerator


class TestPhonedConfGenerator(unittest.TestCase):
    @patch('wazo_confgend.plugins.phoned_conf.phone_access_dao')
    def test_config_yml(self, mock_phone_access_dao):
        authorized_subnets = ['169.254.0.0/16']
        mock_phone_access_dao.get_authorized_subnets.return_value = authorized_subnets
        generator = PhonedConfGenerator({})

        result = generator.generate()

        expected = {'rest_api': {'authorized_subnets': authorized_subnets}}

        assert_that(yaml.safe_load(result), equal_to(expected))
