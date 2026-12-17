# Copyright 2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from io import StringIO

from xivo_dao import asterisk_conf_dao

from wazo_confgend.generators.util import AsteriskFileWriter
from wazo_confgend.types import Dependencies


class QueueSkillRulesConfGenerator:
    def __init__(self, dependencies: Dependencies) -> None:
        pass

    def generate(self) -> str:
        output = StringIO()
        ast_writer = AsteriskFileWriter(output)

        for r in asterisk_conf_dao.find_queue_skillrule_settings():
            ast_writer.write_section(f"skillrule-{r['id']}")
            if 'rule' in r and r['rule'] is not None:
                for rule in r['rule'].split(';'):
                    ast_writer.write_option('rule', rule)

        return output.getvalue()
