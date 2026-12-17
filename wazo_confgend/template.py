# Copyright 2016-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from jinja2 import (
    BaseLoader,
    ChoiceLoader,
    Environment,
    FileSystemLoader,
    PackageLoader,
    Template,
)

from wazo_confgend.generators.util import strip_control_characters


def new_template_helper() -> TemplateHelper:
    loader = ChoiceLoader(
        [
            FileSystemLoader('/etc/wazo-confgend/templates'),
            PackageLoader(__name__, 'templates'),
        ]
    )
    return TemplateHelper(loader)


class TemplateHelper:
    def __init__(self, loader: BaseLoader) -> None:
        self._env = Environment(loader=loader)
        self._env.filters['oneline'] = strip_control_characters

    def get_template(self, name: str) -> _Template:
        filename = f'{name}.jinja'
        return _Template(self._env.get_template(filename))

    def get_customizable_template(self, name: str, custom_part: object) -> _Template:
        filename = f'{name}.jinja'
        filename_custom = f'{name}-{custom_part}.jinja'
        return _Template(self._env.select_template([filename_custom, filename]))

    def get_legacy_contexts_conf(self) -> None:
        # TODO return contextsconf as an OrderedRawConf like previously...
        pass


class _Template:
    def __init__(self, jinja_template: Template) -> None:
        self._jinja_template = jinja_template

    def dump(self, context: Mapping[str, Any]) -> str:
        # XXX do we encode in utf-8 ?
        return self._jinja_template.render(context)
