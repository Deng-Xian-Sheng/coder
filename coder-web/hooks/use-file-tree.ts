"use client"

import { useState, useEffect } from 'react'
import type { FileNode } from '@/components/file-tree'

export function useFileTree() {
    const [data, setData] = useState<FileNode[]>([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<Error | null>(null)

    // 获取文件树数据
    const fetchFileTree = async () => {
        try {
            setLoading(true)
            const response = await fetch(`/api/project/files`)
            if (!response.ok) throw new Error('Failed to fetch file tree')
            const result = await response.json()
            setData(result)
        } catch (err) {
            setError(err as Error)
        } finally {
            setLoading(false)
        }
    }

    useEffect(() => {
        fetchFileTree()
    })

    // TODO: 实时监听文件系统变化
    useEffect(() => {
        // 方案1: WebSocket
        // const ws = new WebSocket(`ws://your-server/projects/${projectId}/watch`)
        // ws.onmessage = (event) => {
        //   const updatedData = JSON.parse(event.data)
        //   setData(updatedData)
        // }
        // return () => ws.close()

        // 方案2: 轮询
        const interval = setInterval(fetchFileTree, 5000)
        return () => clearInterval(interval)

        // 方案3: Server-Sent Events
        // const eventSource = new EventSource(`/api/projects/${projectId}/files/watch`)
        // eventSource.onmessage = (event) => {
        //   setData(JSON.parse(event.data))
        // }
        // return () => eventSource.close()
    })

    return { data, loading, error, refresh: fetchFileTree }
}