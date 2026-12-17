# Copyright 2010-2026 The Wazo Authors  (see the AUTHORS file)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import os


class Cache:
    def get(self, key: str) -> str | None:
        raise NotImplementedError()

    def invalidate(self, key: str) -> None:
        raise NotImplementedError()

    def put(self, key: str, value: str) -> bool:
        raise NotImplementedError()


class FileCache(Cache):
    def __init__(self, basedir: str) -> None:
        super().__init__()
        self.basedir = basedir

    def get(self, key: str) -> str | None:
        path = self._get_path_from_key(key)
        if not os.path.exists(path):
            return None
        with open(path) as f:
            content = f.read()
        return content

    def invalidate(self, key: str) -> None:
        path = self._get_path_from_key(key)
        try:
            os.unlink(path)
        except OSError:
            return

    def put(self, key: str, value: str) -> bool:
        path = self._get_path_from_key(key)
        dir = os.path.dirname(path)
        if not os.path.exists(dir):
            try:
                os.makedirs(dir)
            except Exception:
                return False
        tmp_path = f'{path}.tmp'
        with open(tmp_path, 'w') as f:
            f.write(value)
        os.replace(tmp_path, path)
        return True

    def _get_path_from_key(self, key: str) -> str:
        return os.path.join(self.basedir, key)
