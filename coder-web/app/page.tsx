"use client"

import * as React from "react"
import { PromptInputWithActions } from "@/components/prompt-input";
import { Button } from "@/components/ui/button"
import {
  Command,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from "@/components/ui/command"
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip"
import { HelpCircle, Check } from "lucide-react"
import { Switch } from "@/components/ui/switch"
import { Label } from "@/components/ui/label"
import { ScrollArea } from "@/components/ui/scroll-area"
import { cn } from "@/lib/utils"

type ModelSelect = {
  value: string
  label: string
}
const modelSelects: ModelSelect[] = [
  {
    value: "GLM46",
    label: "智谱46",
  },
  {
    value: "GLM47",
    label: "智谱47",
  },
  {
    value: "GLM48",
    label: "智谱48",
  },
  {
    value: "GLM49",
    label: "智谱49",
  },
  {
    value: "GLM50",
    label: "智谱50",
  },
  {
    value: "GLM51",
    label: "智谱51",
  },
  {
    value: "GLM52",
    label: "智谱52",
  },
  {
    value: "GLM53",
    label: "智谱53",
  },
  {
    value: "GLM54",
    label: "智谱54",
  },
  {
    value: "GLM55",
    label: "智谱55",
  },
  {
    value: "GLM56",
    label: "智谱56",
  },
  {
    value: "GLM57",
    label: "智谱57",
  },
  {
    value: "GLM58",
    label: "DeepSeek-R1-Distill-Llama-8B",
  },

  {
    value: "Claude/Sonnet 4.5",
    label: "Claude/Sonnet 4.5",
  },
]

export default function Page() {
  const [dialogModelOpen, setDialogModelOpen] = React.useState(false)
  const [selectedDialogModel, setSelectedDialogModel] = React.useState<ModelSelect | null>(
    null
  )

  const [writeFileModelOpen, setWriteFileModelOpen] = React.useState(false)
  const [selectedWriteFileModel, setSelectedWriteFileModel] = React.useState<ModelSelect | null>(
    null
  )

  const [IsAddProjectFile, SetIsAddProjectFile] = React.useState(true)

  return (
    <div className="grid h-full grid-rows-[auto_1fr_1fr] gap-4">
      {/* 顶部区域：自动高度 */}
      <div className="flex flex-col items-center gap-8">
        <h1 className="text-5xl font-extralight tracking-wider">
          项目:项目文件夹名称
        </h1>
        <div className="flex gap-8">
          {/* 对话模型选择 */}
          <div className="flex items-center space-x-1">
            <p className="text-muted-foreground text-base">对话模型:</p>
            <Popover open={dialogModelOpen} onOpenChange={setDialogModelOpen}>
              <PopoverTrigger asChild>
                <Button variant="outline" className="p-1 h-6 max-w-40 text-muted-foreground text-sm justify-end truncate">
                  {selectedDialogModel ? <>{selectedDialogModel.label}</> : <>+选择模型</>}
                </Button>
              </PopoverTrigger>
              <PopoverContent className="p-0 w-[200px]" side="right" align="start">
                <Command>
                  <CommandInput placeholder="搜索模型……" />
                  <CommandList>
                    <CommandEmpty>未匹配到任何结果。</CommandEmpty>
                    <CommandGroup>
                      <ScrollArea className="h-70">
                        {modelSelects.map((status) => (
                          <CommandItem
                            key={status.value}
                            value={status.value}
                            onSelect={(value) => {
                              setSelectedDialogModel(
                                modelSelects.find((priority) => priority.value === value) ||
                                null
                              )
                              setDialogModelOpen(false)
                            }}
                            className="flex items-center justify-between"
                          >
                            <span>{status.label}</span>
                            {/* 显示勾选图标 */}
                            <Check
                              className={cn(
                                "h-4 w-4",
                                selectedDialogModel?.value === status.value
                                  ? "opacity-100"
                                  : "opacity-0"
                              )}
                            />
                          </CommandItem>
                        ))}
                      </ScrollArea>
                    </CommandGroup>
                  </CommandList>
                </Command>
              </PopoverContent>
            </Popover>
            {/* 添加带tooltip的问号图标 */}
            <Tooltip>
              <TooltipTrigger asChild>
                <HelpCircle className="h-4 w-4 text-muted-foreground cursor-help" />
              </TooltipTrigger>
              <TooltipContent side="bottom">
                <p>与你对话、复杂推理、输出代码。<br />这是一个全局参数，存储在~/.coder的配置文件中。</p>
              </TooltipContent>
            </Tooltip>
          </div>
          {/* 写文件模型选择 */}
          <div className="flex items-center space-x-1">
            <p className="text-muted-foreground text-base">写文件模型:</p>
            <Popover open={writeFileModelOpen} onOpenChange={setWriteFileModelOpen}>
              <PopoverTrigger asChild>
                <Button variant="outline" className="p-1 h-6 max-w-40 text-muted-foreground text-sm justify-end truncate">
                  {selectedWriteFileModel ? <>{selectedWriteFileModel.label}</> : <>+选择模型</>}
                </Button>
              </PopoverTrigger>
              <PopoverContent className="p-0 w-[200px]" side="right" align="start">
                <Command>
                  <CommandInput placeholder="搜索模型……" />
                  <CommandList>
                    <CommandEmpty>未匹配到任何结果。</CommandEmpty>
                    <CommandGroup>
                      <ScrollArea className="h-70">
                        {modelSelects.map((status) => (
                          <CommandItem
                            key={status.value}
                            value={status.value}
                            onSelect={(value) => {
                              setSelectedWriteFileModel(
                                modelSelects.find((priority) => priority.value === value) ||
                                null
                              )
                              setWriteFileModelOpen(false)
                            }}
                            className="flex items-center justify-between"
                          >
                            <span>{status.label}</span>
                            {/* 显示勾选图标 */}
                            <Check
                              className={cn(
                                "h-4 w-4",
                                selectedWriteFileModel?.value === status.value
                                  ? "opacity-100"
                                  : "opacity-0"
                              )}
                            />
                          </CommandItem>
                        ))}
                      </ScrollArea>
                    </CommandGroup>
                  </CommandList>
                </Command>
              </PopoverContent>
            </Popover>
            {/* 添加带tooltip的问号图标 */}
            <Tooltip>
              <TooltipTrigger asChild>
                <HelpCircle className="h-4 w-4 text-muted-foreground cursor-help" />
              </TooltipTrigger>
              <TooltipContent side="bottom">
                <p>将代码写到文件、生成会话标题。<br />这是一个全局参数，存储在~/.coder的配置文件中。</p>
              </TooltipContent>
            </Tooltip>
          </div>
          {/* 附加项目文件和提示词到会话 */}
          <div className="flex items-center space-x-2">
            <Label htmlFor="IsAddProjectFile" className="text-base text-muted-foreground">附加项目文件</Label>
            <Switch id="IsAddProjectFile" checked={IsAddProjectFile} onCheckedChange={SetIsAddProjectFile} />
            <Tooltip>
              <TooltipTrigger asChild>
                <HelpCircle className="h-4 w-4 text-muted-foreground cursor-help" />
              </TooltipTrigger>
              <TooltipContent side="bottom">
                <p>附加项目文件、提示词到会话</p>
              </TooltipContent>
            </Tooltip>
          </div>
        </div>
      </div>

      {/* 中间区域：PromptInputWithActions */}
      <div className="flex items-center justify-center">
        <PromptInputWithActions />
      </div>
    </div>
  );
}