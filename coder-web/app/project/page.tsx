"use client"

import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
export default function Page() {
    return (
        <div className="flex flex-col">
            <div className="flex-1">
                <h1 className="scroll-m-20 text-center text-5xl font-extralight tracking-wider text-balance">
                    项目:项目文件夹名称
                </h1>
            </div>
            <div className="flex-2 flex justify-center mt-8">
                <div className="w-full max-w-2xl">
                    <div className="grid w-full gap-3">
                        <Label>提示词</Label>
                        <Textarea placeholder="项目介绍、需求、逻辑、当前的任务……" className="min-h-24" />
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
                    </div>
                </div>
            </div>
        </div>
    )
}