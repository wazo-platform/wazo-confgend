# Copyright 2016-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import logging
import signal
import sys
from types import FrameType

import xivo_dao
from xivo import xivo_logging
from xivo.user_rights import change_user

from wazo_confgend.config import load as load_config
from wazo_confgend.server import ConfgendServer
from wazo_confgend.service import ConfgendService

logger = logging.getLogger(__name__)


def main() -> None:
    config = load_config()

    xivo_logging.setup_logging(
        config['log_filename'], debug=config['debug'], log_level=config['log_level']
    )

    if config['user']:
        change_user(config['user'])

    xivo_dao.init_db(config['db_uri'])
    service = ConfgendService(config['cache'], config)

    signal.signal(signal.SIGTERM, _stop)

    address = (config['listen_address'], config['listen_port'])
    with ConfgendServer(address, service) as server:
        logger.info("Listening to TCP port %s on address %s", address[1], address[0])
        server.serve_forever()


def _stop(signum: int, frame: FrameType | None) -> None:
    logger.info("Stopping on signal %s", signal.Signals(signum).name)
    sys.exit(0)
