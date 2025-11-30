import os
import json
from fastapi import FastAPI, APIRouter
import uvicorn
import file, project
from typing import Any, Dict, List
import token_count
import config
import messages

app = FastAPI()
api_router = APIRouter(prefix="/api")

@api_router.get("/scan_file_tree", response_model=List[Dict[str, Any]])
def scan_file_tree():
    with open(config.CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
        c = json.load(f)

    disabled_image = False
    if "vl" not in  c["big_model_id"].lower() and "gpt" not in c["big_model_id"].lower():
        disabled_image = True
    
    return file.scan_file_tree(disabled_image)

@api_router.get("/get_project_selected_file_list", response_model=dict[str, Any])
def get_project_selected_file_list():
    c = project.get_config()
    current_token = token_count.token_count(c["project_selected_file_list"])
    return {"list": c["project_selected_file_list"], "context_len": token_count.CONTEXT_LEN, "current_token": current_token} 

@api_router.put("/update_project_selected_file_list")
def update_project_selected_file_list(file_path_list: list[str]):
    project.update_project_selected_file_list(file_path_list)
    current_token = token_count.token_count(file_path_list)
    return {"context_len": token_count.CONTEXT_LEN, "current_token": current_token}

@api_router.get("/project_prompt",response_model=str)
def get_project_prompt():
    c = project.get_config()
    return c["project_prompt"]

@api_router.put("/project_prompt")
def update_project_prompt(project_prompt: str):
    return project.update_project_prompt(project_prompt)

@api_router.get("/get_message_list_sort_update_desc", response_model=list[object])
def get_message_list_sort_update_desc(page: int, size: int):
    return messages.get_message_list_sort_update_desc(page, size)

@api_router.get("/get_one_message", response_model=object)
def get_one_message(message_uuid: str):
    return messages.get_one_message(message_uuid)

@api_router.get("get_project_name", response_model=str)
def get_project_name():
    return os.path.basename(os.path.normpath(file.get_root_dir()))

app.include_router(api_router)

if __name__ == "__main__":
    config.cli()
    with open(config.CONFIG_FILE_PATH, "r") as f:
        c = json.load(f)
    project.create_config()
    messages.create_messages_dir()
    uvicorn.run("main:app", host=c["host"], port=c["port"], reload=False)