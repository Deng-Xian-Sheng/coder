import os
import json
from fastapi import FastAPI, APIRouter
import uvicorn
import file, project
from typing import Any, Dict, List
import token_count

app = FastAPI()
api_router = APIRouter(prefix="/api")

CONFIG_FILE_PATH = os.path.expanduser("~/.coder/config.json")

def cli():
    if not os.path.exists(CONFIG_FILE_PATH):
        os.makedirs(os.path.dirname(CONFIG_FILE_PATH), exist_ok=True)
        with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump({
                "base_url":"",
                "access_token":"",
                "host":"",
                "port":0,
                "big_model_id":"",
                "mini_model_id":""
            }, f, ensure_ascii=False, indent=4)

    with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
        c = json.load(f)
        if c["base_url"] and c["access_token"] and c["host"] and c["port"]:
            return

    c["base_url"] = input("请输入OpenAIAPI兼容的base_url，直接回车则使用魔塔社区的：").strip()
    if not c["base_url"]:
        c["base_url"] = "https://api-inference.modelscope.cn/v1"
    
    c["access_token"] = input("请输入模型接口的access_token：").strip()
    if not c["access_token"]:
        print("access_token 不能为空，请重新来过")
        exit(1)
    
    c["host"] = input("请输入Web服务允许的IP，127.0.0.1或者0.0.0.0之类，直接回车则使用0.0.0.0：").strip()
    if not c["host"]:
        c["host"] = "0.0.0.0"

    c["port"] = input("请输入Web服务监听端口，直接回车则使用10101：").strip()
    if not c["port"]:
        c["port"] = 10101

    with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=4)

@api_router.get("/scan_file_tree", response_model=List[Dict[str, Any]])
def scan_file_tree():
    with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
        c = json.load(f)

    disabled_image = False
    if "vl" not in  c["big_model_id"].lower() and "gpt" not in c["big_model_id"].lower():
        disabled_image = True
    
    return file.scan_file_tree(disabled_image)

@api_router.get("/get_project_selected_file_list", response_model=dict[str, any])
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

app.include_router(api_router)

if __name__ == "__main__":
    cli()
    with open(CONFIG_FILE_PATH, "r") as f:
        c = json.load(f)
    project.create_config()
    uvicorn.run("main:app", host=c["host"], port=c["port"], reload=False)