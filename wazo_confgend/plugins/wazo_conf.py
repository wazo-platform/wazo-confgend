# Copyright 2015-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import yaml
from xivo_dao.resources.infos import dao as infos_dao

from wazo_confgend.types import Dependencies


class WazoUUIDConfGenerator:
    def __init__(self, dependencies: Dependencies) -> None:
        pass

    def generate(self) -> str:
        content = {'uuid': infos_dao.get().uuid}
        return yaml.safe_dump(content)
