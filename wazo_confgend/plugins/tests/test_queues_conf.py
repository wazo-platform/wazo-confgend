# Copyright 2012-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later


import unittest
from unittest.mock import Mock, patch

from hamcrest import assert_that, has_item, is_not, starts_with

from wazo_confgend.generators.tests.util import assert_config_equal

from ..queues_conf import QueuesConfGenerator


class TestQueuesConfGenerator(unittest.TestCase):
    def setUp(self):
        self.generator = QueuesConfGenerator({})

    @patch('xivo_dao.asterisk_conf_dao.find_queue_settings', Mock(return_value=[]))
    @patch(
        'xivo_dao.asterisk_conf_dao.find_queue_general_settings', Mock(return_value=[])
    )
    @patch(
        'xivo_dao.asterisk_conf_dao.find_queue_members_settings', Mock(return_value=[])
    )
    def test_empty_sections(self):
        assert_config_equal(
            self.generator.generate(),
            '''
            [general]
        ''',
        )

    @patch(
        'xivo_dao.asterisk_conf_dao.find_queue_members_settings', Mock(return_value=[])
    )
    @patch('xivo_dao.asterisk_conf_dao.find_queue_settings', Mock(return_value=[]))
    @patch('xivo_dao.asterisk_conf_dao.find_queue_general_settings')
    def test_general_section(self, find_queue_general_settings):
        find_queue_general_settings.return_value = [
            {'var_name': 'autofill', 'var_val': 'no'},
        ]

        assert_config_equal(
            self.generator.generate(),
            '''
            [general]
            autofill = no
        ''',
        )
        find_queue_general_settings.assert_called_once_with()

    @patch(
        'xivo_dao.asterisk_conf_dao.find_queue_general_settings', Mock(return_value=[])
    )
    @patch('xivo_dao.asterisk_conf_dao.find_queue_settings')
    @patch('xivo_dao.asterisk_conf_dao.find_queue_members_settings')
    def test_queues_section(self, find_queue_members_settings, find_queue_settings):
        find_queue_settings.return_value = [
            {
                'name': 'grp-supertenant-42f6b00e-0181-427b-b885-cf0b95893762',
                'label': 'group 1',
                'wrapuptime': 0,
                'joinempty': '',
                'leaveempty': '',
            }
        ]
        find_queue_members_settings.return_value = [
            ('PJSIP/abc', '1', '', ''),
            ('iface', '2', 'name', 'state_iface'),
        ]

        assert_config_equal(
            self.generator.generate(),
            '''
            [general]

            ; group 1
            [grp-supertenant-42f6b00e-0181-427b-b885-cf0b95893762]
            wrapuptime = 0
            member = PJSIP/abc,1,,
            member = iface,2,name,state_iface
        ''',
        )
        find_queue_settings.assert_called_once_with()
        find_queue_members_settings.assert_called_once_with(
            'grp-supertenant-42f6b00e-0181-427b-b885-cf0b95893762'
        )

    @patch(
        'xivo_dao.asterisk_conf_dao.find_queue_general_settings', Mock(return_value=[])
    )
    @patch(
        'xivo_dao.asterisk_conf_dao.find_queue_members_settings', Mock(return_value=[])
    )
    @patch('xivo_dao.asterisk_conf_dao.find_queue_settings')
    def test_queue_label_on_one_line(self, find_queue_settings):
        find_queue_settings.return_value = [
            {'name': 'q1', 'label': 'Sales\nextra = line', 'wrapuptime': 0}
        ]

        lines = self.generator.generate().split('\n')

        assert_that(lines, is_not(has_item(starts_with('extra'))))
        assert_that(lines, has_item('; Salesextra = line'))
