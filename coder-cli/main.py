import os
import json

CONFIG_FILE_PATH = os.path.expanduser("~/.coder/config.json")

def cli():
    if not os.path.exists(CONFIG_FILE_PATH):
        os.makedirs(os.path.dirname(CONFIG_FILE_PATH), exist_ok=True)
        with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump({
                "base_url":"",
                "access_token":""
            }, f, ensure_ascii=False, indent=4)

    with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
        c = json.load(f)
        if c["base_url"] and c["access_token"]:
            return

    c["base_url"] = input("请输入OpenAIAPI兼容的base_url，为空则使用魔塔社区的：").strip()
    c["access_token"] = input("请输入模型接口的access_token：").strip()
    if not c["base_url"]:
        c["base_url"] = "https://api-inference.modelscope.cn/v1"

    with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=4)

if __name__ == "__main__":
    cli()