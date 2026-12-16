# Copyright 2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

import unittest
from unittest.mock import patch

from wazo_confgend.generators.tests.util import assert_config_equal

from ..queueskills_conf import QueueSkillsConfGenerator


class TestQueueSkillsConfGenerator(unittest.TestCase):
    @patch('xivo_dao.asterisk_conf_dao.find_agent_queue_skills_settings')
    def test_generate(self, find_agent_queue_skills_settings):
        find_agent_queue_skills_settings.return_value = [
            {'id': 1, 'name': 'test-skill', 'weight': 10},
        ]
        generator = QueueSkillsConfGenerator({})

        assert_config_equal(
            generator.generate(),
            """
            [agent-1]
            test-skill = 10
            """,
        )
        find_agent_queue_skills_settings.assert_called_once_with()
