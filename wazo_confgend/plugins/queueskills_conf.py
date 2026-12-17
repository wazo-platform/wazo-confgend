# Copyright 2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from io import StringIO

from xivo_dao import asterisk_conf_dao

from wazo_confgend.generators.util import AsteriskFileWriter
from wazo_confgend.types import Dependencies


class QueueSkillsConfGenerator:
    def __init__(self, dependencies: Dependencies) -> None:
        pass

    def generate(self) -> str:
        output = StringIO()
        ast_writer = AsteriskFileWriter(output)

        agent_id = None
        for sk in asterisk_conf_dao.find_agent_queue_skills_settings():
            if agent_id != sk['id']:
                ast_writer.write_section(f"agent-{sk['id']:d}")
                agent_id = sk['id']
            ast_writer.write_option(sk['name'], sk['weight'])

        return output.getvalue()
