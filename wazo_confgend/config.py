# Copyright 2016-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from typing import Any, NotRequired, TypedDict, cast

from xivo.chain_map import ChainMap
from xivo.config_helper import read_config_file_hierarchy
from xivo.xivo_logging import get_log_level_by_name


class TemplatesConfigDict(TypedDict):
    contextsconf: str
    modulesconf: str


class ConfgendConfigDict(TypedDict):
    config_file: str
    extra_config_files: str
    debug: bool
    user: str
    log_level: int
    log_filename: str
    cache: str
    listen_address: str
    listen_port: int
    db_uri: str
    templates: TemplatesConfigDict
    plugins: dict[str, str]
    enabled_asterisk_modules: NotRequired[dict[str, bool]]


_DEFAULT_CONFIG: dict[str, Any] = {
    'config_file': '/etc/wazo-confgend/config.yml',
    'extra_config_files': '/etc/wazo-confgend/conf.d',
    'debug': False,
    'user': 'wazo-confgend',
    'log_level': 'info',
    'log_filename': '/var/log/wazo-confgend.log',
    'cache': '/var/cache/wazo-confgend',
    'listen_address': '127.0.0.1',
    'listen_port': 8669,
    'db_uri': 'postgresql://asterisk:proformatique@localhost/asterisk?application_name=wazo-confgend',
    'templates': {
        'contextsconf': '/etc/wazo-confgend/templates/contexts.conf',
        'modulesconf': '/etc/wazo-confgend/templates/modules.conf.jinja2',
    },
    'plugins': {
        'asterisk.confbridge.conf': 'wazo',
        'asterisk.features.conf': 'wazo',
        'asterisk.hep.conf': 'wazo',
        'asterisk.modules.conf': 'wazo',
        'asterisk.musiconhold.conf': 'wazo',
        'asterisk.pjsip.conf': 'wazo',
        'asterisk.rtp.conf': 'wazo',
        'provd.network.yml': 'wazo',
        'wazo.uuid.yml': 'wazo',
        'phoned.config.yml': 'wazo',
        'asterisk.queueskills.conf': 'wazo',
        'asterisk.queueskillrules.conf': 'wazo',
        'asterisk.queues.conf': 'wazo',
        'asterisk.res_parking.conf': 'wazo',
        'asterisk.iax.conf': 'wazo',
        'asterisk.voicemail.conf': 'wazo',
        'asterisk.sccp.conf': 'wazo',
        'asterisk.extensions.conf': 'wazo',
    },
}


def load() -> ConfgendConfigDict:
    file_config = read_config_file_hierarchy(_DEFAULT_CONFIG)
    reinterpreted_config = _get_reinterpreted_raw_values(
        ChainMap(file_config, _DEFAULT_CONFIG)
    )
    config = ChainMap(reinterpreted_config, file_config, _DEFAULT_CONFIG)
    return cast(ConfgendConfigDict, config)


def _get_reinterpreted_raw_values(config: ChainMap) -> dict[str, Any]:
    result: dict[str, Any] = {}

    if config.get('listen_address') == '*':
        result = {'listen_address': ''}

    log_level = config.get('log_level')
    if log_level:
        result['log_level'] = get_log_level_by_name(log_level)

    return result
