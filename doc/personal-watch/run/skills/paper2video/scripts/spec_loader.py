# -*- coding: utf-8 -*-
"""加载 <project>/spec.py（唯一的「内容」文件：PAPER + SCENES + 时长参数）。"""
import importlib.util
import os


def load_spec(project):
    path = os.path.abspath(os.path.join(project, "spec.py"))
    if not os.path.exists(path):
        raise SystemExit(f"缺 spec.py: {path} —— 用 scripts/new_project.py 生成项目骨架")
    s = importlib.util.spec_from_file_location("video_spec", path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def g(obj, name, default=None):
    """getattr with default"""
    v = getattr(obj, name, default)
    return default if v is None else v
