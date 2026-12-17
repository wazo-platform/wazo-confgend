# Copyright 2011-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import itertools
from collections.abc import Iterable, Iterator
from io import StringIO
from typing import Any, TextIO

from xivo_dao import asterisk_conf_dao
from xivo_dao.resources.voicemail import dao as voicemail_dao

from wazo_confgend.generators.util import AsteriskFileWriter, strip_control_characters
from wazo_confgend.types import Dependencies


class VoicemailConfGenerator:
    def __init__(self, dependencies: Dependencies) -> None:
        pass

    def generate(self) -> str:
        output = StringIO()
        _VoicemailConf(_VoicemailGenerator.build()).generate(output)
        return output.getvalue()


class _VoicemailGenerator:
    @classmethod
    def build(cls) -> _VoicemailGenerator:
        return cls(voicemail_dao.find_all_by(enabled=True))

    def __init__(self, voicemails: Iterable[Any]) -> None:
        self._voicemails = voicemails

    def generate(self) -> str:
        output = ''
        for context, voicemails in self.group_voicemails():
            output += self.format_context(context)
            output += '\n'
            output += self.format_voicemails(voicemails)
            output += '\n\n'
        return output

    def group_voicemails(self) -> Iterator[tuple[str, Iterator[Any]]]:
        return itertools.groupby(self._voicemails, lambda v: v.context)

    def format_context(self, context: str) -> str:
        return f'[{strip_control_characters(context)}]'

    def format_voicemails(self, voicemails: Iterable[Any]) -> str:
        return '\n'.join(self.format_voicemail(v) for v in voicemails)

    def format_voicemail(self, voicemail: Any) -> str:
        parts = (
            voicemail.password or '',
            voicemail.name or '',
            voicemail.email or '',
            voicemail.pager or '',
            self.format_options(voicemail),
        )

        line = ','.join(parts)

        return strip_control_characters(f'{voicemail.number} => {line}')

    def format_options(self, voicemail: Any) -> str:
        options: list[tuple[str, str]] = []

        if voicemail.language is not None:
            options.append(('language', voicemail.language))
        if voicemail.timezone is not None:
            options.append(('tz', voicemail.timezone))
        if voicemail.attach_audio is not None:
            options.append(('attach', self.format_bool(voicemail.attach_audio)))
        if voicemail.delete_messages is not None:
            options.append(
                ('deletevoicemail', self.format_bool(voicemail.delete_messages))
            )
        if voicemail.max_messages is not None:
            options.append(('maxmsg', str(voicemail.max_messages)))

        options += voicemail.options

        return '|'.join(f'{key}={self.escape_string(value)}' for key, value in options)

    def format_bool(self, value: bool | None) -> str:
        if value is True:
            return 'yes'
        return 'no'

    def escape_string(self, value: str) -> str:
        return (
            value.replace('\n', '\\n')
            .replace('\r', '\\r')
            .replace('\t', '\\t')
            .replace('|', '')
        )


class _VoicemailConf:
    def __init__(self, voicemail_generator: _VoicemailGenerator) -> None:
        self.voicemail_generator = voicemail_generator
        self._voicemail_settings = asterisk_conf_dao.find_voicemail_general_settings()

    def generate(self, output: TextIO) -> None:
        ast_writer = AsteriskFileWriter(output)
        self._gen_general_section(ast_writer)
        ast_writer.write_newline()
        self._gen_zonemessages_section(ast_writer)
        output.write(f'\n{self.voicemail_generator.generate()}\n')

    def _gen_general_section(self, ast_writer: AsteriskFileWriter) -> None:
        ast_writer.write_section('general')
        for item in self._voicemail_settings:
            if item['category'] == 'general':
                opt_name = item['var_name']
                if opt_name == 'emailbody':
                    opt_val = self._format_emailbody(item['var_val'])
                else:
                    opt_val = item['var_val']
                ast_writer.write_option(opt_name, opt_val)

    def _format_emailbody(self, emailbody: str) -> str:
        return emailbody.replace('\n', '\\n')

    def _gen_zonemessages_section(self, ast_writer: AsteriskFileWriter) -> None:
        ast_writer.write_section('zonemessages')
        for item in self._voicemail_settings:
            if item['category'] == 'zonemessages':
                ast_writer.write_option(item['var_name'], item['var_val'])
