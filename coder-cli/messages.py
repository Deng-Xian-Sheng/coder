from __future__ import annotations
import datetime
import project
import file
import os
import json
import uuid

MESSAGES_FILE_DIR = "messages"

# create-2025-11-22-xxxx-xxxx-xxxx-xxxx.json
# {
#     "uuid":"xxxx-xxxx-xxxx-xxxx",
#     "title":"",
#     "update_time":datetime.now().isoformat(),
#     "content":list[object],
# }

def create_messages_dir():
    project_dir = file.get_root_dir()
    if os.path.exists(project_dir):
        return
    os.makedirs(project_dir, exist_ok=True)

def _get_project_messages_path()->str:
    project_dir = file.get_root_dir()
    code_dir = os.path.join(project_dir, project.CODER_DATA_DIR_NAME)
    project_messages_path = os.path.join(code_dir, MESSAGES_FILE_DIR)
    return project_messages_path

def _find_file_path_by_uuid(message_uuid: str)->str:
    messages_path = _get_project_messages_path()
    file_list = os.listdir(messages_path)
    file_list = sorted(file_list, key=lambda x: x, reverse=True)
    find_file = ""
    for v in file_list:
        if message_uuid not in v:
            continue
        find_file = v
        break
    file_path = os.path.join(messages_path, find_file)
    return file_path

def add_title(message_uuid: str, title: str):
    file_path = _find_file_path_by_uuid(message_uuid)
    with open(file_path, "r", encoding="utf-8") as f:
        file_data = json.load(f)
    file_data["title"] = title
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(file_data, f, ensure_ascii=False, indent=4)

def create_message(message: list[object])->str:
    message_uuid = uuid.uuid4()
    file_name = f"create-{datetime.now().strftime("%Y-%m-%d")}-{message_uuid}.json"
    messages_path = _get_project_messages_path()
    file_path = os.path.join(messages_path, file_name)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump({
            "uuid": message_uuid,
            "title":"",
            "update_time": datetime.now().isoformat(),
            "content": message,
        }, f, ensure_ascii=False, indent=4)
    return message_uuid

def get_message_list_sort_update_desc(page: int, size: int)->list[object]:
    messages_path = _get_project_messages_path()
    messages_file = os.listdir(messages_path)
    messages = []
    for v in messages_file:
        with open(os.path.join(messages_path, v), "r", encoding="utf-8") as f:
            messages.append(json.load(f))

    messages = sorted(messages, key=lambda x: x['update_time'], reverse=True)

    return messages[(page-1) * size:page * size]

def get_one_message(message_uuid: str)->object:
    file_path = _find_file_path_by_uuid(message_uuid)
    with open(file_path, "r", encoding="utf-8") as f:
        file_data = json.load(f)
    return file_data

__all__ = ["create_messages_dir", "get_message_list_sort_update_desc", "add_title", "create_message", "get_one_message"]