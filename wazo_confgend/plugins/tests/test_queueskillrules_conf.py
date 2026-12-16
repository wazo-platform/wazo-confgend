# Copyright 2011-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later


import unittest
from unittest.mock import patch

from hamcrest import assert_that, has_item, is_not, starts_with

from wazo_confgend.generators.tests.util import assert_config_equal

from ..queueskillrules_conf import QueueSkillRulesConfGenerator


class TestQueueSkillRulesConfGenerator(unittest.TestCase):
    def setUp(self):
        self.generator = QueueSkillRulesConfGenerator({})

    @patch('xivo_dao.asterisk_conf_dao.find_queue_skillrule_settings')
    def test_generate(self, find_queue_skillrule_settings):
        find_queue_skillrule_settings.return_value = [
            {'id': 1, 'name': 'test-rule-1', 'rule': 'rule-1;rule-2'},
            {'id': 2, 'name': 'test-rule-2', 'rule': 'rule-3;rule-4'},
        ]
        assert_config_equal(
            self.generator.generate(),
            """
            [skillrule-1]
            rule = rule-1
            rule = rule-2

            [skillrule-2]
            rule = rule-3
            rule = rule-4
            """,
        )
        find_queue_skillrule_settings.assert_called_once_with()

    @patch('xivo_dao.asterisk_conf_dao.find_queue_skillrule_settings')
    def test_generate_on_one_line(self, find_queue_skillrule_settings):
        find_queue_skillrule_settings.return_value = [
            {'id': 1, 'name': 'r', 'rule': 'a\nextra = line;b'},
        ]

        lines = self.generator.generate().split('\n')

        assert_that(lines, is_not(has_item(starts_with('extra'))))
        assert_that(lines, has_item('rule = aextra = line'))
