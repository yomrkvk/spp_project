"use client";
import { useState } from "react";
import { Play, Save, AlertCircle } from "lucide-react";
import { api } from "@/lib/api";
import type { SppNode } from "@/types";

interface Props {
  checkedIds: Set<number>;
  selectedDate: string;
  sessionId: string;
  pendingRedisKey: string | null;
  onDistribute: (nodes: SppNode[], redisKey: string) => void;
  onSave: () => Promise<void>;
}

export function DistributionPanel({
  checkedIds,
  selectedDate,
  sessionId,
  pendingRedisKey,
  onDistribute,
  onSave,
}: Props) {
  const [amount, setAmount] = useState("");
  const [running, setRunning] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const canRun = checkedIds.size > 0 && Number(amount) > 0 && selectedDate;

  async function handleRun() {
    if (!canRun) return;
    setRunning(true);
    setError(null);
    try {
      const result = await api.distribute({
        selected_ids: Array.from(checkedIds),
        total_amount: Number(amount),
        spp_date: selectedDate,
        session_id: sessionId,
      });
      onDistribute(result.nodes, result.redis_key);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка выполнения");
    } finally {
      setRunning(false);
    }
  }

  async function handleSave() {
    setSaving(true);
    setError(null);
    try {
      await onSave();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка сохранения");
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="card p-4">
      <h2 className="font-semibold text-gray-800 mb-3">Распределение суммы</h2>

      <div className="flex flex-wrap items-end gap-3">
        <div className="flex flex-col gap-1 min-w-[200px]">
          <label htmlFor="amount" className="text-xs text-gray-500">
            Общая сумма, руб.
          </label>
          <input
            id="amount"
            type="number"
            min={0}
            step={0.01}
            className="input"
            placeholder="например 1 000 000"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
          />
        </div>

        <div className="flex gap-2">
          <button
            type="button"
            className="btn-primary"
            disabled={!canRun || running}
            onClick={handleRun}
          >
            <Play className="w-4 h-4" />
            {running ? "Выполнение..." : "Выполнить"}
          </button>

          <button
            type="button"
            className="btn-secondary"
            disabled={!pendingRedisKey || saving}
            onClick={handleSave}
          >
            <Save className="w-4 h-4" />
            {saving ? "Сохранение..." : "Сохранить вариант"}
          </button>
        </div>
      </div>

      {checkedIds.size === 0 && (
        <p className="text-xs text-gray-400 mt-2">
          Выберите узлы в дереве для распределения
        </p>
      )}

      {error && (
        <div className="flex items-center gap-2 mt-3 text-red-600 text-sm bg-red-50 rounded-lg p-3">
          <AlertCircle className="w-4 h-4 flex-none" />
          {error}
        </div>
      )}
    </div>
  );
}
