"use client"

import { useState, useEffect } from 'react'
import { Checkbox } from '@/components/ui/checkbox'
import { ChevronRight, ChevronDown, Folder, Image, FileText, File } from 'lucide-react'
import { cn } from '@/lib/utils'

export type FileType = 'folder' | 'image' | 'text' | 'other'

export interface FileNode {
    name: string
    type: FileType
    path: string
    disabled?: boolean
    children?: FileNode[]
}

interface FileTreeProps {
    data: FileNode[]
    selectedPaths?: string[]
    onSelectionChange?: (paths: string[]) => void
}

export function FileTree({ data, selectedPaths = [], onSelectionChange }: FileTreeProps) {
    const [selected, setSelected] = useState<Set<string>>(new Set(selectedPaths))

    // 同步外部状态
    useEffect(() => {
        setSelected(new Set(selectedPaths))
    }, [selectedPaths])

    // 获取所有可选的子节点路径
    const getSelectableChildren = (node: FileNode): string[] => {
        if (node.type !== 'folder' || !node.children) {
            return node.disabled ? [] : [node.path]
        }

        return node.children.flatMap(child => getSelectableChildren(child))
    }

    // 检查节点的选中状态
    const getCheckState = (node: FileNode): 'checked' | 'unchecked' | 'indeterminate' => {
        if (node.type !== 'folder') {
            return selected.has(node.path) ? 'checked' : 'unchecked'
        }

        const selectableChildren = getSelectableChildren(node)
        if (selectableChildren.length === 0) return 'unchecked'

        const selectedChildren = selectableChildren.filter(path => selected.has(path))

        if (selectedChildren.length === 0) return 'unchecked'
        if (selectedChildren.length === selectableChildren.length) return 'checked'
        return 'indeterminate'
    }

    // 处理选中变化
    const handleCheckChange = (node: FileNode, checked: boolean) => {
        const newSelected = new Set(selected)

        if (node.type === 'folder') {
            const selectableChildren = getSelectableChildren(node)
            selectableChildren.forEach(path => {
                if (checked) {
                    newSelected.add(path)
                } else {
                    newSelected.delete(path)
                }
            })
        } else {
            if (checked) {
                newSelected.add(node.path)
            } else {
                newSelected.delete(node.path)
            }
        }

        setSelected(newSelected)
        onSelectionChange?.(Array.from(newSelected))
    }

    return (
        <div className="w-full">
            {data.map((node) => (
                <TreeNode
                    key={node.path}
                    node={node}
                    level={0}
                    selected={selected}
                    getCheckState={getCheckState}
                    onCheckChange={handleCheckChange}
                />
            ))}
        </div>
    )
}

interface TreeNodeProps {
    node: FileNode
    level: number
    selected: Set<string>
    getCheckState: (node: FileNode) => 'checked' | 'unchecked' | 'indeterminate'
    onCheckChange: (node: FileNode, checked: boolean) => void
}

function TreeNode({ node, level, selected, getCheckState, onCheckChange }: TreeNodeProps) {
    const [expanded, setExpanded] = useState(false)
    const checkState = getCheckState(node)
    const isFolder = node.type === 'folder'

    const getIcon = (type: FileType) => {
        const iconClass = "h-4 w-4"
        switch (type) {
            case 'folder':
                return <Folder className={iconClass} />
            case 'image':
                return <Image className={iconClass} />
            case 'text':
                return <FileText className={iconClass} />
            default:
                return <File className={iconClass} />
        }
    }

    return (
        <div>
            <div
                className={cn(
                    "flex items-center gap-2 py-1.5 px-2 hover:bg-accent rounded-sm",
                    node.disabled && "opacity-50"
                )}
                style={{ paddingLeft: `${level * 20 + 8}px` }}
            >
                {/* 展开/折叠图标 */}
                {isFolder && (
                    <button
                        onClick={() => setExpanded(!expanded)}
                        className="p-0 h-4 w-4 flex items-center justify-center hover:bg-accent-foreground/10 rounded"
                    >
                        {expanded ? (
                            <ChevronDown className="h-3 w-3" />
                        ) : (
                            <ChevronRight className="h-3 w-3" />
                        )}
                    </button>
                )}
                {!isFolder && <div className="w-4" />}

                {/* 复选框 */}
                <Checkbox
                    checked={checkState === 'checked' || checkState === 'indeterminate'}
                    disabled={node.disabled}
                    onCheckedChange={(checked) => onCheckChange(node, checked === true)}
                    className={cn(
                        checkState === 'indeterminate' && [
                            "relative [&_svg]:hidden",
                            "before:content-['-'] before:absolute before:inset-0 before:flex before:items-center before:justify-center before:text-primary-foreground before:text-sm before:font-normal"
                        ]
                    )}
                />

                {/* 文件图标 */}
                <div
                    onClick={() => isFolder && setExpanded(!expanded)}
                    className={cn("flex items-center gap-2 flex-1", isFolder && "cursor-pointer")}
                >
                    {getIcon(node.type)}
                    <span className="text-sm">{node.name}</span>
                </div>
            </div>

            {/* 子节点 */}
            {isFolder && expanded && node.children && (
                <div>
                    {node.children.map((child) => (
                        <TreeNode
                            key={child.path}
                            node={child}
                            level={level + 1}
                            selected={selected}
                            getCheckState={getCheckState}
                            onCheckChange={onCheckChange}
                        />
                    ))}
                </div>
            )}
        </div>
    )
}