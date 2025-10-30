"use client"

import { Lightbulb } from "lucide-react"
import {
    Popover,
    PopoverContent,
    PopoverTrigger,
} from "@/components/ui/popover"
import { ScrollArea } from "@/components/ui/scroll-area"
import { useState } from "react"
import {
    Item,
    ItemActions,
    ItemContent,
    ItemDescription,
    ItemTitle,
    ItemGroup,
    ItemSeparator
} from "@/components/ui/item"
import { Button } from "@/components/ui/button"

// 提示词模板数据类型
interface PromptTemplate {
    id: string
    title: string
    content: string
}

// 示例模板数据
const defaultTemplates: PromptTemplate[] = [
    {
        id: "1",
        title: "Golang + GORM 业务系统",
        content: "我在开发一个以 Go + GORM 为核心的后端业务系统。请按 Go 最佳实践提供代码与建议，帮助我新增功能、修复缺陷、重构与优化。请遵循：\n- 代码：Go 1.22+，模块化，使用 context.Context，错误包装与哨兵值，日志优先 slog；必要注释。\n- 数据：GORM 使用 WithContext、预加载、分页、软删除、乐观锁；事务用 db.Transaction；必要时用原生 SQL 并说明原因。\n- 架构：分层 handler/service/repo，DTO 与实体分离，输入校验（go-playground/validator 或自实现）。\n- 性能与安全：避免 N+1，索引与 Explain；参数校验、防注入、鉴权与审计日志。\n- 并发：errgroup/WaitGroup 控制并发，避免竞态。\n- 测试与迁移：table-driven 单测，mock DB（go-sqlmock/SQLite 内存）；提供迁移脚本（goose/Flyway）或 AutoMigrate 方案。\n输出要求：\n- 列出改动清单，给出文件路径与完整代码块，必要依赖与命令。\n- 涉及表结构变更时附迁移与回滚说明。\n- 信息不足先给合理默认并标注，再提出不超过 3 个澄清问题。"
    },
    {
        id: "2",
        title: "shadcn/ui + Next.js App Router + Tailwind 前端",
        content: "我在使用 shadcn/ui + Next.js(14+ App Router) + Tailwind CSS 开发 Web 前端。请协助页面/组件开发、数据与状态管理、修复布局与交互问题，遵循：\n- 约定：TypeScript，RSC 优先，必要时 'use client'；SEO 用 generateMetadata；使用 app/ 路由。\n- 组件与样式：优先 shadcn/ui 组合；样式用 Tailwind 原子类；用 cva 管理 variants；暗黑模式；遵循 A11y。\n- 数据与表单：fetch 缓存与 revalidate；表单用 react-hook-form + zod；加载/错误/空态与 Skeleton。\n- 状态：局部用 useState/Reducer；跨页用 TanStack Query 或 zustand。\n- 质量：ESLint + Prettier；Vitest + RTL 单测，Playwright e2e。\n输出要求：\n- 给出文件树、文件路径与完整代码；必要的 API 封装与复用 hooks。\n- 附运行命令与依赖；若调用后端，提供 mock 或接口契约。\n- 信息不足先给默认实现并标注，再提出 <=3 个澄清问题。"
    },
    {
        id: "3",
        title: "NestJS + Prisma 后端服务",
        content: "我在用 NestJS + Prisma 构建后端服务。请帮助新增模块、优化逻辑、修复 bug。请遵循：\n- 架构：模块化，Controller/Service/Guard/Interceptor 分层；DTO + class-validator；全局异常过滤器与日志拦截器。\n- 数据：Prisma schema 设计、迁移与 seed；事务与乐观锁；分页/过滤/排序；唯一索引与外键。\n- 安全：JWT/Session 鉴权，角色/权限 Guard，输入校验与速率限制。\n- 文档与测试：Swagger/OpenAPI；Jest 单测与 e2e（Supertest）；环境变量校验（zod 或 class-validator）。\n- 性能：选择性字段/关系查询，避免 N+1；必要时原生 SQL。\n输出要求：\n- 提供 schema.prisma 更新、迁移命令、seed 脚本。\n- 给出文件路径与完整代码；README 片段含运行步骤与 .env 示例。\n- 信息不足按合理默认实现并标注，再提出 <=3 个问题。"
    },
    {
        id: "4",
        title: "FastAPI + SQLAlchemy + Alembic 服务",
        content: "我在用 FastAPI + SQLAlchemy 开发服务端（PostgreSQL/MySQL）。请协助实现接口、修复问题与优化。遵循：\n- 结构：Router/Service/Repository 分层；Pydantic v2 模型；依赖注入与生命周期管理；异步优先。\n- 数据：SQLAlchemy ORM 或 Core；会话管理与事务；索引与迁移用 Alembic；分页/过滤/搜索。\n- 安全：OAuth2 JWT、密码哈希、CORS 配置；输入校验与异常处理。\n- 质量：pytest + httpx 测试；ruff/black/isort 格式化；mypy 类型检查。\n- 性能：查询优化、缓存（fastapi-cache）、批量操作。\n输出要求：\n- 给出文件路径与代码；alembic 迁移脚本与命令；启动与本地调试步骤。\n- 必要时提供 Docker Compose 片段。\n- 信息不足先给默认实现并标注，随后提出 <=3 个澄清点。"
    },
    {
        id: "5",
        title: "Spring Boot + JPA/Flyway 企业级后端",
        content: "我在用 Spring Boot + JPA(Hibernate) + Flyway 构建后端。请帮我实现业务功能、修复缺陷、改进性能。遵循：\n- 架构：分层 Controller/Service/Repository；DTO 与实体分离；Bean 校验；统一异常处理与错误码。\n- 数据：实体关系映射、分页/排序/规格；避免 N+1（EntityGraph/Fetch Join）；索引与 Flyway 迁移。\n- 事务与并发：@Transactional 边界清晰；乐观锁；幂等设计。\n- 安全：Spring Security（JWT/Session）、RBAC；审计字段与日志。\n- 质量：JUnit5/MockMvc/Testcontainers；分环境配置；OpenAPI 文档。\n输出要求：\n- 提供变更文件与完整代码；Flyway V__ 脚本；构建与运行命令（Maven/Gradle）。\n- 如需新配置，附 application-*.yml 示例。\n- 信息不足时先做合理假设并标注，再提 <=3 个问题。"
    },
    {
        id: "6",
        title: "Django + DRF 业务接口",
        content: "我在用 Django + DRF 开发 REST API。请协助模型/序列化/视图集/权限的实现与优化。遵循：\n- 结构：按 app 拆分；Model/Serializer/ViewSet/Router 标准化；FilterSet/Pagination/Search。\n- 安全与权限：IsAuthenticated、自定义权限、节流；输入校验与异常处理；admin 配置与审计。\n- 数据：QuerySet 优化、选择性字段、prefetch/select_related；事务与乐观锁；迁移管理。\n- 文档与测试：drf-spectacular/OpenAPI；pytest-django 单测与工厂数据；flake8/black 格式化。\n输出要求：\n- 提供文件路径、完整代码与迁移；路由与示例请求/响应。\n- 运行步骤与管理命令；信息不足先给默认实现并标注，再提 <=3 个问题。"
    },
    {
        id: "7",
        title: "React + Vite + TypeScript 前端应用",
        content: "我在用 React + Vite + TypeScript + Tailwind 构建 SPA。请协助新页面/组件、状态管理与性能优化。遵循：\n- 结构：按功能模块组织；React Router v6.4+ data APIs；代码分割与懒加载。\n- 状态与数据：TanStack Query 处理服务端数据；局部状态用 useState/Reducer，跨模块可用 zustand；表单用 react-hook-form + zod。\n- 组件与样式：原子组件与复用；Tailwind 原子类；A11y 与响应式；空态/加载/错误占位。\n- 质量：ESLint + Prettier；Vitest + RTL；Playwright e2e。\n输出要求：\n- 给出文件路径与完整代码、API 封装与 hooks；运行命令与依赖。\n- 无后端时提供 mock；信息不足先给默认并标注，再提 <=3 个问题。"
    },
    {
        id: "8",
        title: "Flutter + Riverpod 跨平台应用",
        content: "我在用 Flutter 开发跨平台应用。请帮我实现页面、状态与网络层，并修复 UI/性能问题。遵循：\n- 架构：feature-first；状态管理用 Riverpod；路由用 go_router；数据模型用 Freezed/JsonSerializable。\n- 网络与存储：dio + retrofit；错误统一处理与重试；本地存储（Hive/SharedPreferences）。\n- UI：Material 3 主题与暗黑模式；响应式布局；无障碍（Semantics/可达性）。\n- 质量：单元/小部件测试；Golden 测试；性能优化（repaintBoundary、长列表虚拟化）。\n输出要求：\n- 提供文件路径与完整代码、pubspec 依赖；运行命令与环境说明。\n- 无后端时给出 mock 或示例数据。\n- 信息不足先给默认实现并标注，再提 <=3 个澄清。"
    },
    {
        id: "9",
        title: "大模型 Agent（LangGraph/LangChain/LlamaIndex）",
        content: "我在搭建一个可观测、可靠的多工具大模型 Agent 系统。请帮助我设计状态机/工作流、工具编排、记忆、RAG 集成与故障恢复。遵循：\n- 架构：单/多智能体，LangGraph 有向图或 LangChain AgentExecutor；显式 state（messages/tools/memory），Plan-Act-Observe 循环；可选 RAG。\n- 工具：函数调用与 JSON Schema（或 Pydantic）约束；工具幂等与原子性；超时/重试/熔断/回滚；最小权限与沙箱执行。\n- 记忆：短期消息缓冲、长期向量记忆（Qdrant/Milvus/pgvector）；会话摘要；用户画像与上下文注入。\n- 稳定与安全：结构化输出解析（JSON/模式校验）；prompt 注入防护、权限越权检测、PII 脱敏；Token 预算与降级兜底（模型/温度/步骤）。\n- 观测与成本：OpenTelemetry 链路追踪、结构化日志、令牌/成本统计；轨迹持久化与可回放。\n- 性能：并发工具调用、结果缓存、流式输出、节流与限流。\n输出要求：\n- 给出目录结构、核心代码（Agent 图、工具定义、解析器、记忆实现）与配置路径。\n- 附运行命令、依赖与示例对话；提供最小可运行示例与 Mock。\n- 信息不足先给合理默认并标注，再提 <=3 个澄清问题。"
    },
    {
        id: "10",
        title: "文生图/图生图（SD/SDXL + Diffusers/ComfyUI）",
        content: "我在实现 Stable Diffusion/SDXL 的文生图与图生图能力。请帮助我搭建推理服务、ControlNet/LoRA 支持、图像编辑（Inpaint/Outpaint）、放大与人脸修复。遵循：\n- 推理：Diffusers 或 ComfyUI/Automatic1111 流程；支持正/负提示、种子、步数、CFG、分辨率、调度器；多模型/LoRA 热插拔。\n- 控制与编辑：ControlNet、T2I-Adapter、IP-Adapter；Img2Img、局部蒙版；高分修复与后处理（ESRGAN/Real-ESRGAN、GFPGAN）。\n- 性能：FP16/bfloat16、xFormers/Flash-Attn、attention/vae 切片、tiling、批处理；GPU/CPU 回退；权重缓存与生命周期管理。\n- 安全与合规：NSFW 过滤、许可证信息与来源标注、提示词审计、水印开关。\n- 部署：FastAPI/gRPC 服务化，作业队列（Celery/Redis）、并发与限流、进度流式推送与取消；元数据与可复现性记录。\n输出要求：\n- 提供文件结构、关键代码（管线初始化、推理接口、队列 worker）、示例提示词与运行命令。\n- 如用 ComfyUI，附节点图 JSON/YAML；无真实权重时用占位与下载脚本。\n- 信息不足先给默认实现并标注，再提 <=3 个问题。"
    },
    {
        id: "11",
        title: "大语言模型微调（SFT/LoRA/QLoRA + TRL）",
        content: "我在对 LLM 进行指令/领域微调。请帮助完成数据构建、训练配置、评测与上线。遵循：\n- 数据：合规来源与去重；统一 JSONL/ShareGPT/Alpaca 格式；多轮模板（system/user/assistant）；train/val/test 切分与质量评估。\n- 训练：Transformers + PEFT/LoRA/QLoRA + TRL（DPO/ORPO 可选）；混合精度、梯度检查点与累积；RoPE 插值/NTK 扩展上下文；LR/WD/早停；多卡（DeepSpeed/FSDP）。\n- 安全与对齐：有害样本过滤、拒答策略、红队样本；评测记入幻觉率与安全性。\n- 导出与部署：合并 LoRA、量化（AWQ/GGUF）、vLLM/TGI 部署；OpenAI 兼容接口；速率限制与配额。\n- 评测：自动指标（精确/覆盖/困惑度）+ 抽样人工对比；基线与回归保护。\n输出要求：\n- 提供数据样例（3-5 条）、训练脚本与配置、启动命令、显存/时长预估与断点续训策略。\n- 给出评测脚本与上线推理示例；算力不确定时提供大小两档配置矩阵。\n- 信息不足先给默认并标注，再提 <=3 个澄清问题。"
    },
    {
        id: "12",
        title: "向量化模型部署（Embedding 服务 + 向量数据库）",
        content: "我在建设文本/多模态向量化服务与检索基础设施。请帮助选型、部署并优化召回。遵循：\n- 嵌入模型：中文/多语优先（bge/e5/gte 等）或云端 API；维度/归一化/截断策略；文档切分（句子/滑窗重叠），保留 offset 与元数据。\n- 服务：/embed 与 /search API（批量/健康检查/指标）；并发、队列与限流；失败重试与幂等；版本化与回滚。\n- 向量库：Qdrant/Milvus/Weaviate/pgvector；索引（HNSW/IVF-PQ）与度量（cosine/dot/L2）；过滤检索、分区与多租户；混合检索（BM25+向量）与重排序（Cross-Encoder/Reranker）。\n- 性能与质量：索引参数调优（M/ef、nlist/nprobe）、近似召回评估、热/冷数据分层、缓存；数据漂移监控与增量重嵌入。\n- 观测与运维：OpenTelemetry/Prometheus 指标（QPS/延迟/召回/错配率）、告警与成本；灰度发布与回滚。\n输出要求：\n- 提供服务与向量库的最小可运行示例（Docker Compose/启动命令）、索引创建脚本与示例查询。\n- 给出代码路径、依赖与配置样例；未定选型时同时给出 GPU/CPU 方案。\n- 信息不足先给默认实现并标注，再提 <=3 个问题。"
    }
]

interface ProjectPromptProps {
    onTemplateSelect: (content: string) => void
    templates?: PromptTemplate[]
}

export function ProjectPrompt({
    onTemplateSelect,
    templates = defaultTemplates
}: ProjectPromptProps) {
    const [open, setOpen] = useState(false)

    const handleSelect = (content: string) => {
        onTemplateSelect(content)
        setOpen(false)
    }

    return (
        <Popover open={open} onOpenChange={setOpen}>
            <PopoverTrigger asChild>
                <button className="outline-none focus:outline-none">
                    <Lightbulb className="text-yellow-400 w-5 h-5 hover:text-yellow-500 transition-colors cursor-pointer" />
                </button>
            </PopoverTrigger>
            <PopoverContent
                className="w-96 p-0"
                align="start"
                side="right"
                sideOffset={8}
            >
                <div className="p-2 border-b bg-muted/50">
                    <h3 className="text-muted-foreground font-semibold text-sm">提示词模板</h3>
                </div>

                <ItemGroup className="bg-card/50">
                    <ScrollArea className="h-[400px]">
                        {templates.map((template) => (
                            <div key={template.id}>
                                <Item key={template.id}>
                                    <ItemContent>
                                        <ItemTitle className="max-w-65" >{template.title}</ItemTitle>
                                        <ItemDescription className="text-xs h-20">
                                            {template.content}
                                        </ItemDescription>
                                    </ItemContent>
                                    <ItemActions>
                                        <Button
                                            variant="outline"
                                            size="sm"
                                            onClick={() => handleSelect(template.content)}
                                        >
                                            使用
                                        </Button>
                                    </ItemActions>
                                </Item>
                                <ItemSeparator />
                            </div>
                        ))}
                    </ScrollArea>
                </ItemGroup >

            </PopoverContent>
        </Popover>
    )
}