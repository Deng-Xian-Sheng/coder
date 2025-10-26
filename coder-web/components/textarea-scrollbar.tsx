import * as React from "react"

import { cn } from "@/lib/utils"
import { Textarea } from "@/components/ui/textarea"

function TextareaWithScrollbar({ className, ...props }: React.ComponentProps<"textarea">) {
    return (
        <Textarea
            className={cn(
                // 滚动条美化样式
                "[&::-webkit-scrollbar]:w-2.5",
                "[&::-webkit-scrollbar-track]:bg-transparent",
                "[&::-webkit-scrollbar-thumb]:bg-border",
                "[&::-webkit-scrollbar-thumb]:rounded-full",
                "[&::-webkit-scrollbar-thumb:hover]:bg-border/80",
                "scrollbar-thin scrollbar-thumb-border scrollbar-track-transparent",
                className
            )}
            {...props}
        />
    )
}

export { TextareaWithScrollbar }