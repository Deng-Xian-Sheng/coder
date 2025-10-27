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

type Status = {
  value: string
  label: string
}
const statuses: Status[] = [
  {
    value: "GLM4.6",
    label: "智谱4.6",
  },
  {
    value: "Claude/Sonnet 4.5",
    label: "Claude/Sonnet 4.5",
  },
]

export default function Page() {
  const [open, setOpen] = React.useState(false)
  const [selectedStatus, setSelectedStatus] = React.useState<Status | null>(
    null
  )

  return (
    <div className="grid h-full grid-rows-[auto_1fr_1fr] gap-4">
      {/* 顶部区域：自动高度 */}
      <div className="flex flex-col items-center gap-4">
        <h1 className="text-5xl font-extralight tracking-wider">
          项目:项目文件夹名称
        </h1>
        <div className="flex gap-4">
          {/* 模型选择 */}
          <div className="flex items-center space-x-1">
            <p className="text-muted-foreground text-base">对话模型:</p>
            <Popover open={open} onOpenChange={setOpen}>
              <PopoverTrigger asChild>
                <Button variant="outline" className="p-1 h-6 max-w-40 text-muted-foreground text-sm">
                  {selectedStatus ? <>{selectedStatus.label}</> : <>+选择模型</>}
                </Button>
              </PopoverTrigger>
              <PopoverContent className="p-0 w-[170px]" side="right" align="start">
                <Command>
                  <CommandInput placeholder="搜索模型……" />
                  <CommandList>
                    <CommandEmpty>未匹配到任何结果。</CommandEmpty>
                    <CommandGroup>
                      {statuses.map((status) => (
                        <CommandItem
                          key={status.value}
                          value={status.value}
                          onSelect={(value) => {
                            setSelectedStatus(
                              statuses.find((priority) => priority.value === value) ||
                              null
                            )
                            setOpen(false)
                          }}
                        >
                          {status.label}
                        </CommandItem>
                      ))}
                    </CommandGroup>
                  </CommandList>
                </Command>
              </PopoverContent>
            </Popover>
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