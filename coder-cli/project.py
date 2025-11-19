from __future__ import annotations
import file
import os
import json

CODER_DATA_DIR_NAME = ".coder"

def create_config():
    project_dir = file.get_root_dir()
    code_dir = os.path.join(project_dir, CODER_DATA_DIR_NAME)
    project_config_path = os.path.join(code_dir, "config.json")
    if os.path.exists(project_config_path):
        return
    os.makedirs(code_dir, exist_ok=True)
    with open(project_config_path, "w", encoding="utf-8") as f:
        json.dump({
            "project_prompt": "",
            "project_selected_file_list":[],
        }, f, ensure_ascii=False, indent=4)

def _get_project_config_path()->str:
    project_dir = file.get_root_dir()
    code_dir = os.path.join(project_dir, CODER_DATA_DIR_NAME)
    project_config_path = os.path.join(code_dir, "config.json")
    return project_config_path

def get_config()->any:
    project_config_path = _get_project_config_path()
    if not os.path.exists(project_config_path):
        raise FileNotFoundError(project_config_path)
    with open(project_config_path, "r", encoding="utf-8") as f:
        c = json.load(f)
    return c

def update_project_selected_file_list(file_path_list: list[str]):
    project_config_path = _get_project_config_path()
    if not os.path.exists(project_config_path):
        raise FileNotFoundError(project_config_path)
    
    with open(project_config_path, "r", encoding="utf-8") as f:
        c = json.load(f)

    c["project_selected_file_list"] = file_path_list 

    with open(project_config_path, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=4)
    

def update_project_prompt(project_prompt: str):
    project_config_path = _get_project_config_path()
    if not os.path.exists(project_config_path):
        raise FileNotFoundError(project_config_path)
    
    with open(project_config_path, "r", encoding="utf-8") as f:
        c = json.load(f)

    c["project_prompt"] = project_prompt 

    with open(project_config_path, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=4)

__all__ = ["create_config", "get_config", "update_project_selected_file_list", "update_project_prompt"]