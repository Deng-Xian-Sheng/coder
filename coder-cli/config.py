from __future__ import annotations
import os
import json
import openai_api
import getpass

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
        if c["base_url"] and c["access_token"] and c["host"] and c["port"] and c["big_model_id"] and c["mini_model_id"]:
            return

    c["base_url"] = input("请输入OpenAIAPI兼容的base_url，直接回车则使用魔塔社区的：").strip()
    if not c["base_url"]:
        c["base_url"] = "https://api-inference.modelscope.cn/v1"
    
    c["access_token"] = getpass.getpass("请输入模型接口的access_token：").strip()
    if not c["access_token"]:
        print("access_token 不能为空，请重新来过")
        exit(1)

    with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=4)

    models_3_str =  "，".join(openai_api.get_models()[0:3])
    print("请选择一个大模型，再选择一个小模型")
    print(models_3_str)
    c["big_model_id"] = input("请输入大模型：")
    c["mini_model_id"] = input("请输入小模型：")
    
    c["host"] = input("请输入Web服务允许的IP，127.0.0.1或者0.0.0.0之类，直接回车则使用0.0.0.0：").strip()
    if not c["host"]:
        c["host"] = "0.0.0.0"

    c["port"] = input("请输入Web服务监听端口，直接回车则使用10101：").strip()
    if not c["port"]:
        c["port"] = 10101

    with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=4)

__all__ = ["cli", "CONFIG_FILE_PATH"]