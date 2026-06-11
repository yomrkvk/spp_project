import { SppApp } from "@/components/SppApp";

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-brand-600 flex items-center justify-content-center">
          <span className="text-white font-bold text-xs ml-1.5 mt-1">СПП</span>
        </div>
        <div>
          <h1 className="text-base font-semibold leading-tight">Управление структурой программ и проектов</h1>
          <p className="text-xs text-gray-500">Каскадное распределение бюджетов</p>
        </div>
      </header>
      <main className="flex-1 p-6">
        <SppApp />
      </main>
    </div>
  );
}
