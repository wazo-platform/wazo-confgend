# Copyright 2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol, TypedDict

from .config import ConfgendConfigDict
from .template import TemplateHelper

Handler = Callable[[], str | None]


class Dependencies(TypedDict):
    config: ConfgendConfigDict
    tpl_helper: TemplateHelper


class Generator(Protocol):
    def generate(self) -> str | None:
        ...
