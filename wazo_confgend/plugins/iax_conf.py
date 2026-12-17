# Copyright 2011-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from io import StringIO
from typing import Any

from xivo_dao import asterisk_conf_dao

from wazo_confgend.generators.util import AsteriskFileWriter
from wazo_confgend.types import Dependencies


def write_allow_rules(allowed: str, ast_writer: AsteriskFileWriter) -> None:
    ast_writer.write_option('disallow', 'all')
    for value in allowed.split(','):
        ast_writer.write_option('allow', value)


class IaxConfGenerator:
    def __init__(self, dependencies: Dependencies) -> None:
        pass

    def generate(self) -> str:
        output = StringIO()
        ast_writer = AsteriskFileWriter(output)
        self._generate_general(ast_writer)
        self._generate_call_limits(ast_writer)
        for trunk in asterisk_conf_dao.find_iax_trunk_settings():
            self._generate_trunk(trunk, ast_writer)
        return output.getvalue()

    def _generate_general(self, ast_writer: AsteriskFileWriter) -> None:
        ast_writer.write_section('general')

        for item in asterisk_conf_dao.find_iax_general_settings():
            name, value = item['var_name'], item['var_val']
            if value is None:
                continue

            if name == 'register':
                ast_writer.write_object_option(name, value)

            elif name not in ['allow', 'disallow']:
                ast_writer.write_option(name, value)

            elif name == 'allow':
                write_allow_rules(value, ast_writer)

    def _generate_call_limits(self, ast_writer: AsteriskFileWriter) -> None:
        call_limits = asterisk_conf_dao.find_iax_calllimits_settings()
        if call_limits:
            ast_writer.write_section('callnumberlimits')
            for auth in call_limits:
                name = f"{auth['destination']}/{auth['netmask']}"
                ast_writer.write_option(name, auth['calllimits'])

    def _generate_trunk(self, trunk: Any, ast_writer: AsteriskFileWriter) -> None:
        ast_writer.write_section(trunk.name)

        exclude_options = (
            'id',
            'name',
            'protocol',
            'category',
            'commented',
            'disallow',
        )
        for k, v in trunk.all_options(exclude=exclude_options):
            if v in (None, ''):
                continue

            if k == 'allow':
                write_allow_rules(v, ast_writer)
            else:
                ast_writer.write_option(k, v)
