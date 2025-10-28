"use client"

import * as React from "react"
import {
  AudioWaveform,
  Command,
  CirclePlus,
  FolderOpenDot,
} from "lucide-react"

import { NavFavorites } from "@/components/nav-favorites"
import { NavMain } from "@/components/nav-main"
import {
  Sidebar,
  SidebarContent,
  SidebarHeader,
  SidebarRail,
} from "@/components/ui/sidebar"

// This is sample data.
const data = {
  navMain: [
    {
      title: "新建会话",
      url: "/",
      icon: CirclePlus,
    },
    {
      title: "项目管理",
      url: "/project",
      icon: FolderOpenDot,
    },
  ],
  favorites: [
    {
      name: "修复BUG",
      url: "/id",
    },
    {
      name: "修复BUG1",
      url: "/id",
    },
    {
      name: "修复BUG2",
      url: "/id",
    },
    {
      name: "修复BUG3",
      url: "/id",
    },
    {
      name: "修复BUG4",
      url: "/id",
    },
    {
      name: "修复BUG5",
      url: "/id",
    },
    {
      name: "修复BUG6",
      url: "/id",
    },
  ],
}

export function AppSidebar({ ...props }: React.ComponentProps<typeof Sidebar>) {
  return (
    <Sidebar className="border-r-0" {...props}>
      <SidebarHeader>
        <NavMain items={data.navMain} />
      </SidebarHeader>
      <SidebarContent>
        <NavFavorites favorites={data.favorites} />
      </SidebarContent>
      <SidebarRail />
    </Sidebar>
  )
}
