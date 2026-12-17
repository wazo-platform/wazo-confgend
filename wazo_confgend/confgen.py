# Copyright 2011-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import logging
import time

import twisted.python.failure
from twisted.internet.protocol import Protocol, ServerFactory
from xivo_dao.helpers.db_utils import session_scope

from wazo_confgend import cache
from wazo_confgend.config import ConfgendConfigDict
from wazo_confgend.handler import (
    CachedHandlerFactoryDecorator,
    MultiHandlerFactory,
    NullHandlerFactory,
    PluginHandlerFactory,
)
from wazo_confgend.template import new_template_helper
from wazo_confgend.types import Dependencies

logger = logging.getLogger(__name__)


class Confgen(Protocol):
    factory: ConfgendFactory

    def connectionMade(self) -> None:
        logger.info("connection established")

    def connectionLost(self, reason: twisted.python.failure.Failure) -> None:
        logger.info("connection lost: %s", reason.getErrorMessage())
        super().connectionLost(reason=reason)

    def commandReceived(self, cmd: str, args: list[str]) -> None:
        logger.debug(
            "command received cmd_length=%d, args_count=%d", len(cmd), len(args)
        )
        try:
            resource, filename = cmd.split('/')
        except ValueError:
            logger.error("cannot split %s", cmd)
            return

        content = self.factory.generate(resource, filename, *args)
        if content:
            self.transport.write(content.encode("utf-8"))

    def dataReceived(self, data: bytes) -> None:
        logger.debug("data received bytes_count=%d", len(data))

        text = data.decode("utf-8")
        try:
            t1 = time.time()
            line = text.replace('\n', '')

            if ' ' in line:
                cmd, trailing = line.split(' ', 1)
                args = [arg for arg in trailing.split(' ') if arg]
            else:
                cmd, args = line, []

            self.commandReceived(cmd, args)

            t2 = time.time()

            logger.info("serving %s in %.3f seconds", line, t2 - t1)
        finally:
            self.transport.loseConnection()


class ConfgendFactory(ServerFactory):
    protocol = Confgen

    def __init__(self, cachedir: str, config: ConfgendConfigDict) -> None:
        tpl_helper = new_template_helper()
        dependencies: Dependencies = {
            'config': config,
            'tpl_helper': tpl_helper,
        }
        self._cache = cache.FileCache(cachedir)
        self._handler_factory = MultiHandlerFactory(
            [
                CachedHandlerFactoryDecorator(
                    PluginHandlerFactory(config, dependencies)
                ),
                NullHandlerFactory(),
            ]
        )

    def generate(self, resource: str, filename: str, *args: str) -> str | None:
        logger.info(
            "Generating conf for resource=%s and filename=%s with args=%s",
            resource,
            filename,
            args,
        )
        cache_key = f'{resource}/{filename}'
        if 'invalidate' in args:
            self._cache.invalidate(cache_key)
            return None
        elif 'cached' in args:
            content = self._get_cached_content(cache_key)
            if content is None:
                content = self._generate_and_cache(cache_key, resource, filename)
            return content
        else:
            content = self._generate_and_cache(cache_key, resource, filename)
            if content is None:
                content = self._get_cached_content(cache_key)
            return content

    def _generate_and_cache(
        self, cache_key: str, resource: str, filename: str
    ) -> str | None:
        with session_scope(read_only=True) as session:
            try:
                session.connection(
                    execution_options={'isolation_level': 'REPEATABLE READ'}
                )
                handler = self._handler_factory.get(resource, filename)
                content = handler()
                return self._encode_and_cache(cache_key, content)
            except Exception:
                logger.error('unexpected error raised by handler', exc_info=True)
                return None

    def _get_cached_content(self, cache_key: str) -> str | None:
        try:
            return self._cache.get(cache_key)
        except AttributeError:
            logger.warning("No cached content for %s", cache_key)
            return None

    def _encode_and_cache(self, cache_key: str, content: str | None) -> str | None:
        if content is None:
            return None

        encoded_content = content
        self._cache.put(cache_key, encoded_content)
        return encoded_content
