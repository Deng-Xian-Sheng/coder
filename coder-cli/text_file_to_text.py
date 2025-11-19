from __future__ import annotations
import file
import os
import pathlib

def file_list_to_text(file_list: list[str])->str:
    project_dir = file.get_root_dir()
    text = ""
    for v in file_list:
        absolute_path = os.path.join(project_dir, v)
        type_str = file.get_type(absolute_path)
        if type_str != 'text':
            continue
        try:
            with open(absolute_path, "r", encoding="utf-8") as f:
                text += f"""{v}
```{pathlib.Path(v).suffix}
{f.read()}
```

"""
        except FileNotFoundError:
            # 在文件被选中之后，被人为通过IDE删除，是有可能的
            text += f"""{v}
文件被删除了。

"""
    
    return text

__all__ = ["file_list_to_text"]