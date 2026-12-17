# Copyright 2015-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import logging
from collections.abc import Mapping
from io import StringIO
from typing import Any

from xivo_dao import asterisk_conf_dao

from wazo_confgend.generators.util import AsteriskFileWriter
from wazo_confgend.types import Dependencies

logger = logging.getLogger(__name__)


class FeaturesConfGenerator:
    def __init__(self, dependencies: Dependencies) -> None:
        pass

    def _generate_general(
        self, settings: Mapping[str, Any], ast_file: AsteriskFileWriter
    ) -> None:
        ast_file.write_section('general')
        ast_file.write_options(settings['general_options'])

    def _generate_featuremap(
        self, settings: Mapping[str, Any], ast_file: AsteriskFileWriter
    ) -> None:
        ast_file.write_section('featuremap')
        ast_file.write_options(settings['featuremap_options'])

    def _generate_applicationmap(
        self, settings: Mapping[str, Any], ast_file: AsteriskFileWriter
    ) -> None:
        ast_file.write_section('applicationmap')
        ast_file.write_options(settings['applicationmap_options'])

    def generate(self) -> str:
        logger.debug("Generating config for features.conf")
        settings = asterisk_conf_dao.find_features_settings()
        output = StringIO()
        ast_file = AsteriskFileWriter(output)
        self._generate_general(settings, ast_file)
        logger.debug("Generated general section for features.conf")
        self._generate_featuremap(settings, ast_file)
        logger.debug("Generated featuremap section for features.conf")
        self._generate_applicationmap(settings, ast_file)
        logger.debug("Generated applicationmap section for features.conf")
        return output.getvalue()
