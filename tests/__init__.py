# -*- coding: utf-8 -*-

import os

from botpy.ext.cog_yaml import read

# 默认读取 .test.yaml（含真实凭证，已被 .gitignore 忽略）；
# 本地没有该文件时退回仓库自带的示例配置 .test(demo).yaml，保证 pytest 可收集
_config_path = os.path.join(os.path.dirname(__file__), ".test.yaml")
if not os.path.exists(_config_path):
    _config_path = os.path.join(os.path.dirname(__file__), ".test(demo).yaml")
test_config = read(_config_path)
