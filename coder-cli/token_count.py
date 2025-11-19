from __future__ import annotations
import litellm
import text_file_to_text
import file
import os

# 128k
CONTEXT_LEN = 128000

def token_count(file_list: list[str], model_id: str)->int:
    project_dir = file.get_root_dir()
    img_count = 0
    for v in file_list:
        absolute_path = os.path.join(project_dir, v)
        
        if not os.path.exists(absolute_path):
            return
        
        type_str = file.get_type(absolute_path)
        if type_str == "image":
            # 假定模型 ViT‑patch 直接喂 LLM 的路线（LLaVA、MiniGPT‑4 这一类） 粗略估计token
            img_count += 600

    text = text_file_to_text.file_list_to_text(file_list)
    return litellm.token_counter(model=model_id, text=text) + img_count

__all__ = ["token_count"]