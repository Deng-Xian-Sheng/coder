import { PromptInputWithActions } from "@/components/prompt-input";
export default function Page() {
  return (
    <div className="grid h-full grid-rows-[auto_1fr_1fr] gap-4">
      {/* 顶部区域：自动高度 */}
      <div className="flex flex-col items-center gap-4">
        <h1 className="text-5xl font-extralight tracking-wider">
          项目:项目文件夹名称
        </h1>
        <div className="flex gap-4">
          <button className="px-4 py-2 border rounded">选择模型</button>
          <button className="px-4 py-2 border rounded">设置</button>
        </div>
      </div>

      {/* 中间区域：PromptInputWithActions */}
      <div className="flex items-center justify-center">
        <PromptInputWithActions />
      </div>
    </div>
  );
}