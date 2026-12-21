"""核对原生构建的 CMake 输出与随包 NumPy 约束，不导入产品模块。"""
import os
from pathlib import Path
import re

from check_localization_release import AIRSHOW_VERSIONS


NUMPY_VERSION = '1.26.4'
REQUIREMENTS = ('requirements.txt', 'requirements-dev.txt')


def build_numpy(version):
    if version not in AIRSHOW_VERSIONS:
        return None
    # 只读本次 src 配置的输出。缺少扩展目标、版本不明或多次报告均须停止。
    log = Path(os.environ['GITHUB_WORKSPACE']) / 'native-configure.log'
    lines = log.read_text(encoding='utf-8-sig', errors='replace').splitlines()
    versions = [line.partition(':')[2].strip() for line in lines
                if re.match(r'^--\s+Numpy version:', line)]
    if versions != [NUMPY_VERSION]:
        raise ValueError(f'CMake must report NumPy {NUMPY_VERSION} exactly once, got {versions}')
    return versions[0]


def check_numpy_pin(data, name):
    lines = data.decode('utf-8').splitlines()
    pins = [line.strip() for line in lines if re.match(r'^\s*numpy\b', line, re.I)]
    if pins != ['numpy==' + NUMPY_VERSION]:
        raise ValueError(f'{name} must pin NumPy {NUMPY_VERSION} on one active line')


if __name__ == '__main__':
    build_numpy(os.environ['BACKFILL_VERSION'])
