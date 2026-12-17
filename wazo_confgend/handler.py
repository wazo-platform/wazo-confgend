# Copyright 2016-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import logging
from collections.abc import Sequence
from typing import Protocol

from stevedore import driver

from .config import ConfgendConfigDict
from .types import Dependencies, Generator, Handler

logger = logging.getLogger(__name__)


class NoSuchHandler(Exception):
    pass


class HandlerFactory(Protocol):
    def get(self, resource: str, filename: str) -> Handler:
        ...


class CachedHandlerFactoryDecorator:
    def __init__(self, decorated_factory: HandlerFactory) -> None:
        self._factory = decorated_factory
        self._cache: dict[tuple[str, str], Handler] = {}

    def get(self, resource: str, filename: str) -> Handler:
        key = (resource, filename)
        if key not in self._cache:
            self._cache[key] = self._factory.get(resource, filename)
        return self._cache[key]


class MultiHandlerFactory(HandlerFactory):
    def __init__(self, factories: Sequence[HandlerFactory]) -> None:
        self._factories = factories

    def get(self, resource: str, filename: str) -> Handler:
        for handler_factory in self._factories:
            try:
                return handler_factory.get(resource, filename)
            except NoSuchHandler:
                continue
        raise NoSuchHandler()


class PluginHandlerFactory(HandlerFactory):
    def __init__(self, config: ConfgendConfigDict, dependencies: Dependencies) -> None:
        self._config = config
        self._dependencies = dependencies

    def get(self, resource: str, filename: str) -> Handler:
        suffix = f'{resource}.{filename}'
        namespace = f'wazo_confgend.{suffix}'
        driver_name = self._config['plugins'].get(suffix)
        if not driver_name:
            raise NoSuchHandler()

        try:
            generator: Generator = driver.DriverManager(
                namespace=namespace,
                name=driver_name,
                invoke_on_load=True,
                invoke_args=(self._dependencies,),
            ).driver
        except RuntimeError:
            raise NoSuchHandler()
        else:
            logger.info("Loaded plugin %s for namespace %s", driver_name, namespace)
            return generator.generate


class NullHandlerFactory(HandlerFactory):
    class _NullHandler:
        def __init__(self, resource: str, filename: str) -> None:
            self._error_msg = f'No handler found for {resource}/{filename}'

        def generate(self) -> None:
            logger.error(self._error_msg)

    def get(self, resource: str, filename: str) -> Handler:
        return self._NullHandler(resource, filename).generate
