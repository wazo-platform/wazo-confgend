# Copyright 2017-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import collections
import configparser
import itertools
import logging
from collections.abc import Iterable
from typing import Any, TextIO

from wazo_confgend.generators.util import AsteriskFileWriter

logger = logging.getLogger(__name__)


class AsteriskFileGenerator:
    def __init__(self, dao: Any) -> None:
        self.asterisk_file_dao = dao

    def generate(
        self, name: str, output: TextIO, required_sections: Iterable[str] | None = None
    ) -> None:
        file_ = self.asterisk_file_dao.find_by(name=name)
        self._generate_file(file_, output, required_sections)

    def _generate_file(
        self, file_: Any, output: TextIO, required_sections: Iterable[str] | None = None
    ) -> None:
        section_names: set[str] = set()
        writer = AsteriskFileWriter(output)

        if not file_:
            self._generate_missing_sections(writer, section_names, required_sections)
            return

        for section in file_.sections_ordered:
            writer.write_section(section.name)
            section_names.add(section.name)
            for variable in section.variables:
                writer.write_option(variable.key, variable.value or '')

        self._generate_missing_sections(writer, section_names, required_sections)
        writer._write_section_separator()

    def _generate_missing_sections(
        self,
        writer: AsteriskFileWriter,
        sections: set[str],
        required_sections: Iterable[str] | None,
    ) -> None:
        for required_section in required_sections or []:
            if required_section in sections:
                continue
            logger.info(
                'generated an empty section "%s" which was missing from the DB',
                required_section,
            )
            writer.write_section(required_section)
            writer._write_section_separator()
            sections.add(required_section)


class CustomConfigParserStorage(collections.UserDict[str, Any]):
    """configparser storage class customized for asterisk format parsing"""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.data = collections.OrderedDict(self.data)
        self.counter = itertools.count(start=1)

    def __setitem__(self, k: str, v: Any) -> None:
        if isinstance(v, list):
            # if list, we assume this is a new option declaration
            # configparser creates option values as list to deal with multiline values
            self.data[f"{next(self.counter)}:{k}"] = v
        else:
            # this is either a SectionProxy object,
            # or an option value transformed from list form to string(so not a new option)
            self.data[k] = v


class AsteriskConfigParser(configparser.RawConfigParser):
    def section_options(self, section: str) -> list[tuple[str, str]]:
        # Coupled with above CustomConfigParserStorage class as dict_type,
        # we trick configparser into tracking each duplicate option declarations by storing them under different keys
        # This reverts the trick in order to expose duplicate options under their real name
        return [
            (option.split(":", maxsplit=1)[-1], value)
            for option, value in self.items(section)
        ]


def asterisk_parser(food: Iterable[str] | None = None) -> AsteriskConfigParser:
    parser = AsteriskConfigParser(
        dict_type=CustomConfigParserStorage,
        strict=False,
        interpolation=None,
        empty_lines_in_values=False,
        inline_comment_prefixes=[";"],
    )
    if food:
        parser.read_file(food)
    return parser
