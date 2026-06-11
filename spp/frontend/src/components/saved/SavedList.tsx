"use client";
import { Download, Upload, Clock } from "lucide-react";
import { api } from "@/lib/api";
import type { CalculationResult } from "@/types";

interface Props {
  items: CalculationResult[];
  loading: boolean;
  onLoad: (calc: CalculationResult) => void;
}

function formatDate(iso: string) {
  return new Date(iso).toLocaleString("ru-RU", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function formatAmount(amount: string) {
  return Number(amount).toLocaleString("ru-RU", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export function SavedList({ items, loading, onLoad }: Props) {
  function handleExport(id: string) {
    window.open(api.exportUrl(id), "_blank");
  }

  return (
    <div className="flex flex-col gap-3 h-full">
      <h2 className="font-semibold text-gray-800">Сохранённые варианты</h2>

      {loading && (
        <div className="py-8 text-center text-gray-400 text-sm">Загрузка...</div>
      )}

      {!loading && items.length === 0 && (
        <div className="py-8 text-center text-gray-400 text-sm">
          Нет сохранённых расчётов
        </div>
      )}

      <div className="flex flex-col gap-2 overflow-y-auto flex-1">
        {items.map((item) => (
          <div
            key={item.id}
            className="border border-gray-200 rounded-lg p-3 bg-gray-50 hover:bg-white hover:border-brand-200 transition-colors"
          >
            <div className="flex items-start justify-between gap-2">
              <div className="min-w-0">
                <p className="text-sm font-semibold text-gray-800 truncate">
                  {formatAmount(item.total_amount)}{" "}
                  <span className="text-xs font-normal text-gray-400">руб.</span>
                </p>
                <div className="flex items-center gap-1 mt-0.5 text-xs text-gray-400">
                  <Clock className="w-3 h-3 flex-none" />
                  {formatDate(item.created_at)}
                </div>
                <p className="text-xs text-gray-400 mt-0.5">
                  Срез: {new Date(item.spp_valid_date).toLocaleDateString("ru-RU")}
                </p>
              </div>
              <span className="text-xs px-2 py-0.5 bg-green-100 text-green-700 rounded-full whitespace-nowrap">
                {item.status}
              </span>
            </div>

            <div className="flex gap-2 mt-2">
              <button
                type="button"
                className="btn-ghost text-xs py-1 px-2"
                onClick={() => onLoad(item)}
              >
                <Upload className="w-3 h-3" />
                Загрузить
              </button>
              <button
                type="button"
                className="btn-ghost text-xs py-1 px-2"
                onClick={() => handleExport(item.id)}
              >
                <Download className="w-3 h-3" />
                Excel
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
