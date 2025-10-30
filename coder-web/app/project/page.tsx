"use client"

import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { FileTree } from "@/components/file-tree"
import { useFileTree } from "@/hooks/use-file-tree"
import { useState, useCallback, useRef } from "react"
import { ScrollArea } from "@/components/ui/scroll-area"
import { TextareaWithScrollbar } from "@/components/textarea-scrollbar"
import { toast } from "sonner"
import { Progress } from "@/components/ui/progress"
import { IconFile } from "@tabler/icons-react"
import { Button } from "@/components/ui/button"
import {
    Empty,
    EmptyContent,
    EmptyDescription,
    EmptyHeader,
    EmptyMedia,
    EmptyTitle,
} from "@/components/ui/empty"
import { Lightbulb } from "lucide-react"
import { cn } from "@/lib/utils"
import { ProjectPrompt } from "@/components/project-prompt"

export const mockFileTree = [
    {
        name: 'src',
        type: 'folder' as const,
        path: '/src',
        children: [
            {
                name: 'components',
                type: 'folder' as const,
                path: '/src/components',
                children: [
                    { name: 'Button.tsx', type: 'text' as const, path: '/src/components/Button.tsx' },
                    { name: 'logo.png', type: 'image' as const, path: '/src/components/logo.png' },
                ]
            },
            { name: 'App.tsx', type: 'text' as const, path: '/src/App.tsx' },
            { name: 'config.json', type: 'other' as const, path: '/src/config.json' },
            {
                name: 'components',
                type: 'folder' as const,
                path: '/src/components2',
                children: [
                    { name: 'Button.tsx', type: 'text' as const, path: '/src/components2/Button.tsx' },
                    { name: 'logo.png', type: 'image' as const, path: '/src/components2/logo.png' },
                ]
            },
            { name: 'App.tsx', type: 'text' as const, path: '/src2/App.tsx' },
            { name: 'config.json', type: 'other' as const, path: '/src2/config.json', disabled: true },
        ]
    },
    { name: 'package.json', type: 'text' as const, path: '/package.json' },
]
export default function Page() {
    const { data, loading, error } = { data: mockFileTree, loading: false, error: null }

    // tokens 相关的状态
    // todo 调用接口获得真实数据
    const currentTokens = 3500
    const maxTokens = 4096
    const progressValue = (currentTokens / maxTokens) * 100

    const [selectedFiles, setSelectedFiles] = useState<string[]>([])
    const [promptText, setPromptText] = useState("")
    const promptRef = useRef<HTMLTextAreaElement>(null)

    const handleSelectionChange = useCallback(async (paths: string[]) => {
        // 更新本地状态
        setSelectedFiles(paths);
        toast(paths)
    }, []);

    const handleTemplateSelect = useCallback((content: string) => {
        setPromptText(prev => prev ? `${prev}\n\n${content}` : content)
        promptRef.current?.focus()
    }, [])

    return (
        <div className="flex flex-col">
            <div className="flex-1 flex justify-center">
                <h1 className="scroll-m-20 text-5xl font-extralight tracking-wider text-balance">
                    项目:项目文件夹名称
                </h1>
            </div>
            <div className="flex-2 flex justify-center mt-2">
                <div className="w-full max-w-2xl">
                    <div className="grid w-full gap-3">
                        <div className="flex space-x-2">
                            <Label>提示词</Label>
                            <ProjectPrompt onTemplateSelect={handleTemplateSelect} />
                        </div>
                        <TextareaWithScrollbar
                            placeholder="项目介绍、需求、逻辑、当前的任务……"
                            className="max-h-24 bg-muted/50"
                            value={promptText}
                            onChange={(e) => setPromptText(e.target.value)}
                            ref={promptRef}
                        />
                        <p className="text-muted-foreground text-xs">
                            及时更改它，让模型了解你的研发进度；它被附加到每个会话中，多会话复用。
                        </p>
                    </div>
                </div>
            </div>
            <div className="flex-7 flex justify-center mt-8">
                <div className="w-full max-w-2xl">
                    <div className="grid w-full gap-3">
                        <Label>项目文件</Label>
                        {/* 进度条与 tokens 描述的容器 */}
                        <div className="flex items-center gap-3">
                            <span className="text-sm text-muted-foreground whitespace-nowrap">
                                {currentTokens.toLocaleString()} tokens
                            </span>
                            <Progress
                                value={progressValue}
                                className={cn(
                                    "flex-1",
                                    "**:data-[slot=progress-indicator]:transition-colors",
                                    progressValue >= 80 &&
                                    "**:data-[slot=progress-indicator]:bg-linear-to-l " +
                                    "**:data-[slot=progress-indicator]:from-red-500 " +
                                    "**:data-[slot=progress-indicator]:from-0% " +
                                    "**:data-[slot=progress-indicator]:via-primary " +
                                    "**:data-[slot=progress-indicator]:via-20% " +  // 20% 位置就变成主色
                                    "**:data-[slot=progress-indicator]:to-primary"
                                )}
                            />
                            <span className="text-sm text-muted-foreground whitespace-nowrap">
                                {maxTokens.toLocaleString()} tokens
                            </span>
                        </div>
                        <ScrollArea className="max-h-[50vh] min-h-[200px] w-full border rounded-md p-2 bg-card/50">
                            {loading && <p className="text-sm text-muted-foreground">加载中...</p>}
                            {error && <p className="text-sm text-destructive">加载失败: {error.message}</p>}
                            {!loading && !error && data && data.length > 0 && (
                                <FileTree
                                    data={data}
                                    selectedPaths={selectedFiles}
                                    onSelectionChange={handleSelectionChange}
                                />
                            )}
                            {!loading && !error && (!data || data.length == 0) && (
                                <Empty className="border border-dashed">
                                    <EmptyHeader>
                                        <EmptyMedia variant="icon">
                                            <IconFile />
                                        </EmptyMedia>
                                        <EmptyTitle>没有项目文件</EmptyTitle>
                                        <EmptyDescription>
                                            在项目文件夹下创建文件后再来看看
                                        </EmptyDescription>
                                    </EmptyHeader>
                                </Empty>
                            )}
                        </ScrollArea>
                        <p className="text-muted-foreground text-xs">
                            已选择 {selectedFiles.length} 个文件
                        </p>
                    </div>
                </div>
            </div>
        </div>
    )
}