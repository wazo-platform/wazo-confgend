# Copyright 2011-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import TextIO, TypeVar, overload

T = TypeVar('T')

CONTROL_CHARACTERS = re.compile(r'[\x00-\x1f\x7f-\x9f]')


@overload
def strip_control_characters(value: str) -> str:
    ...


@overload
def strip_control_characters(value: T) -> T:
    ...


def strip_control_characters(value: object) -> object:
    if isinstance(value, str):
        return CONTROL_CHARACTERS.sub('', value)
    return value


def format_ast_comment(comment: str) -> str:
    return f'; {strip_control_characters(comment)}'


def format_ast_section(name: str) -> str:
    return f'[{strip_control_characters(name)}]'


def format_ast_section_tpl(name: str) -> str:
    return f'[{strip_control_characters(name)}](!)'


def format_ast_section_using_tpl(name: str, tpl_name: str) -> str:
    name = strip_control_characters(name)
    return f'[{name}]({strip_control_characters(tpl_name)})'


def format_ast_option(name: str, value: object) -> str:
    name, value = strip_control_characters(name), strip_control_characters(value)
    return f'{name} = {value}'.strip()


def format_ast_object_option(name: str, value: object) -> str:
    name, value = strip_control_characters(name), strip_control_characters(value)
    return f'{name} => {value}'.strip()


def format_none_as_empty(value: object) -> object:
    if value is None:
        return ''
    else:
        return value


class AsteriskFileWriter:
    def __init__(self, fobj: TextIO) -> None:
        self._fobj = fobj
        self._first_section = True

    def write_section(self, name: str, comment: str | None = None) -> None:
        self._write_section_separator()
        if comment:
            self._write_line(format_ast_comment(comment))
        self._write_line(format_ast_section(name))

    def write_section_tpl(self, name: str) -> None:
        self._write_section_separator()
        self._write_line(format_ast_section_tpl(name))

    def write_section_using_tpl(self, name: str, tpl_name: str) -> None:
        self._write_section_separator()
        self._write_line(format_ast_section_using_tpl(name, tpl_name))

    def _write_section_separator(self) -> None:
        if self._first_section:
            self._first_section = False
        else:
            self._fobj.write('\n')

    def write_option(self, name: str, value: object) -> None:
        self._write_line(format_ast_option(name, value))

    def write_options(self, options: Iterable[tuple[str, object]]) -> None:
        for name, value in options:
            self.write_option(name, value)

    def write_object_option(self, name: str, value: object) -> None:
        self._write_line(format_ast_object_option(name, value))

    def write_newline(self) -> None:
        self._fobj.write('\n')

    def _write_line(self, line: str) -> None:
        self._fobj.write(f'{line}\n')
