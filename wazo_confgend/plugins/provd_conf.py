# Copyright 2019-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import yaml
from sqlalchemy.orm import Session
from xivo_dao import init_db_from_config
from xivo_dao.alchemy.netiface import Netiface
from xivo_dao.alchemy.provisioning import Provisioning
from xivo_dao.helpers.db_utils import session_scope

from wazo_confgend.types import Dependencies


class ProvdNetworkConfGenerator:
    def __init__(self, dependencies: Dependencies) -> None:
        init_db_from_config(dependencies['config'])

    def get_provd_net4_ip(self, session: Session) -> str | None:
        result = session.query(Provisioning.net4_ip).first()
        if not result:
            return None
        return result.net4_ip

    def get_netiface_net4_ip(self, session: Session) -> str | None:
        result = (
            session.query(Netiface.address)
            .filter(Netiface.networktype == 'voip')
            .first()
        )
        if not result:
            return None
        return result.address

    def get_provd_http_port(self, session: Session) -> int | None:
        result = session.query(Provisioning.http_port).first()
        if not result:
            return None
        return result.http_port

    def get_provd_http_base_url(self, session: Session) -> str | None:
        result = session.query(Provisioning.http_base_url).first()
        if not result:
            return None
        return result.http_base_url

    def generate_http_base_url(self, session: Session) -> str | None:
        http_ip = self.get_provd_net4_ip(session)
        if not http_ip:
            http_ip = self.get_netiface_net4_ip(session)
        if not http_ip:
            return None

        http_port = self.get_provd_http_port(session)
        if not http_port:
            return f'http://{http_ip}'

        return f'http://{http_ip}:{http_port}'

    def generate(self) -> str:
        config: dict[str, dict[str, str]] = {}
        with session_scope(read_only=True) as session:
            http_base_url = self.get_provd_http_base_url(session)
            if not http_base_url:
                http_base_url = self.generate_http_base_url(session)

            if http_base_url:
                config['general'] = {'advertised_http_url': http_base_url}

        return yaml.safe_dump(config, default_flow_style=False)
