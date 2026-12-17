# Copyright 2019-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from io import StringIO

from xivo_dao.resources.asterisk_file import dao as asterisk_file_dao

from wazo_confgend.types import Dependencies

from ..helpers.asterisk import AsteriskFileGenerator


class HEPConfGenerator:
    def __init__(self, dependencies: Dependencies) -> None:
        self.dependencies = dependencies

    def generate(self) -> str:
        asterisk_file_generator = AsteriskFileGenerator(asterisk_file_dao)
        output = StringIO()
        asterisk_file_generator.generate('hep.conf', output)
        return output.getvalue()
