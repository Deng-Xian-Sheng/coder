"use client"

import {
  PencilLine,
  MoreHorizontal,
  Trash2,
  Search,
} from "lucide-react"

import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import {
  SidebarGroup,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuAction,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from "@/components/ui/sidebar"
import {
  CommandDialog,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from "@/components/ui/command"
import { useState } from "react"
import { Button } from "@/components/ui/button"
import { ScrollArea } from "@/components/ui/scroll-area"
import { useRouter } from "next/navigation"
import Link from "next/link"

export function NavFavorites({
  favorites,
}: {
  favorites: {
    id: string
    name: string
    url: string
  }[]
}) {
  const [searchOpen, setSearchOpen] = useState(false)
  const { isMobile } = useSidebar()
  const router = useRouter()

  return (
    <>
      <SidebarGroup className="group-data-[collapsible=icon]:hidden">
        <DropdownMenuSeparator />
        <div className="flex items-center justify-between">
          <SidebarGroupLabel>项目下的会话</SidebarGroupLabel>
          <Button
            size="sm"
            variant="ghost"
            onClick={() => setSearchOpen(true)}
            className="h-7 w-7 p-0"
          >
            <Search className="h-4 w-4" />
          </Button>
        </div>
        <SidebarMenu>
          {favorites.map((item) => (
            <SidebarMenuItem key={item.id}>
              <SidebarMenuButton asChild>
                <Link href={item.url} title={item.name}>
                  <span>{item.name}</span>
                </Link>
              </SidebarMenuButton>
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <SidebarMenuAction showOnHover>
                    <MoreHorizontal />
                    <span className="sr-only">加载更多</span>
                  </SidebarMenuAction>
                </DropdownMenuTrigger>
                <DropdownMenuContent
                  className="w-56 rounded-lg"
                  side={isMobile ? "bottom" : "right"}
                  align={isMobile ? "end" : "start"}
                >
                  <DropdownMenuItem>
                    <PencilLine className="text-muted-foreground" />
                    <span>重命名</span>
                  </DropdownMenuItem>
                  <DropdownMenuItem>
                    <Trash2 className="text-muted-foreground" />
                    <span>删除</span>
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </SidebarMenuItem>
          ))}
          <SidebarMenuItem>
            <SidebarMenuButton className="text-sidebar-foreground/70 text-xs">
              <MoreHorizontal />
              <span>加载更多</span>
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarGroup>
      <CommandDialog open={searchOpen} onOpenChange={setSearchOpen}>
        <CommandInput placeholder="搜索会话..." />
        <CommandList>
          <CommandEmpty>没有找到会话</CommandEmpty>
          <CommandGroup heading="会话">
            <ScrollArea className="h-66">
              {favorites.map((item) => (
                <CommandItem
                  key={item.id}
                  value={item.id}
                  onSelect={() => {
                    setSearchOpen(false)
                    router.push(item.url)
                  }}
                >
                  {item.name}
                </CommandItem>
              ))}
            </ScrollArea>
          </CommandGroup>
        </CommandList>
      </CommandDialog>
    </>
  )
}
