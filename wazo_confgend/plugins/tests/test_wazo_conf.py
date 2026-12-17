# Copyright 2015-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later


import unittest
from collections import namedtuple
from unittest.mock import Mock, patch

import yaml
from hamcrest import assert_that, equal_to

from ..wazo_conf import WazoUUIDConfGenerator

MockedInfo = namedtuple('MockedInfo', ['uuid'])


class TestUUIDyml(unittest.TestCase):
    @patch(
        'wazo_confgend.plugins.wazo_conf.infos_dao.get',
        Mock(return_value=MockedInfo(uuid='sentinel-uuid')),
    )
    def test_uuid_yml(self):
        generator = WazoUUIDConfGenerator({})

        result = generator.generate()

        expected = {
            'uuid': 'sentinel-uuid',
        }

        assert_that(yaml.safe_load(result), equal_to(expected))
