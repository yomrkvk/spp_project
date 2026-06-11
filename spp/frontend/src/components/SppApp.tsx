"use client";
import { useState, useEffect, useCallback } from "react";
import { api } from "@/lib/api";
import { getSessionId } from "@/lib/session";
import { useSessionWs } from "@/hooks/useSessionWs";
import type { SppNode, CalculationResult, WsEvent } from "@/types";
import { DateSelector } from "@/components/tree/DateSelector";
import { SppTree } from "@/components/tree/SppTree";
import { DistributionPanel } from "@/components/distribution/DistributionPanel";
import { SavedList } from "@/components/saved/SavedList";

export function SppApp() {
  const [sessionId, setSessionId] = useState<string>("ssr");

  useEffect(() => {
    setSessionId(getSessionId());
  }, []);

  const [dates, setDates] = useState<string[]>([]);
  const [selectedDate, setSelectedDate] = useState<string>("");
  const [tree, setTree] = useState<SppNode[]>([]);
  const [checkedIds, setCheckedIds] = useState<Set<number>>(new Set());
  const [treeLoading, setTreeLoading] = useState(false);

  const [pendingRedisKey, setPendingRedisKey] = useState<string | null>(null);
  const [savedList, setSavedList] = useState<CalculationResult[]>([]);
  const [savedLoading, setSavedLoading] = useState(false);

  // Load available dates on mount
  useEffect(() => {
    api.getDates().then(({ dates }) => {
      setDates(dates);
      if (dates.length > 0) setSelectedDate(dates[0]);
    });
  }, []);

  // Load tree when date changes
  useEffect(() => {
    if (!selectedDate) return;
    setTreeLoading(true);
    setCheckedIds(new Set());
    api
      .getTree(selectedDate)
      .then(({ nodes }) => setTree(nodes))
      .finally(() => setTreeLoading(false));
  }, [selectedDate]);

  // Load saved calculations
  const loadSaved = useCallback(async () => {
    if (!sessionId || sessionId === "ssr") return;
    setSavedLoading(true);
    api
      .listCalculations(sessionId)
      .then(({ items }) => setSavedList(items))
      .finally(() => setSavedLoading(false));
  }, [sessionId]);

  useEffect(() => {
    loadSaved();
  }, [loadSaved]);

  // WebSocket: receive saved calculation event
  const handleWsMessage = useCallback((event: WsEvent) => {
    if (event.event === "calculation_saved") {
      const record: CalculationResult = {
        id: event.id,
        session_id: event.session_id,
        total_amount: event.total_amount,
        spp_valid_date: event.spp_valid_date,
        status: event.status,
        created_at: event.created_at,
        snapshot: event.snapshot,
      };
      setSavedList((prev) => [record, ...prev]);
      setPendingRedisKey(null);
    }
  }, []);

  useSessionWs(sessionId, handleWsMessage);

  const handleDistribute = useCallback((nodes: SppNode[], redisKey: string) => {
    setTree(nodes);
    setPendingRedisKey(redisKey);
  }, []);

  const handleSave = useCallback(async () => {
    if (!pendingRedisKey) return;
    await api.saveCalculation(pendingRedisKey, sessionId);
    // WS will push the update; no need to reload manually
  }, [pendingRedisKey, sessionId]);

  const handleLoadSnapshot = useCallback(
    (calc: CalculationResult) => {
      setTree(calc.snapshot.nodes);
      setSelectedDate(calc.snapshot.spp_date);
      setPendingRedisKey(null);
    },
    []
  );

  return (
    <div className="grid grid-cols-1 xl:grid-cols-[1fr_360px] gap-6 h-full">
      {/* Left column: tree + distribution */}
      <div className="flex flex-col gap-4">
        <div className="card p-4 flex flex-col gap-4">
          <div className="flex items-center justify-between flex-wrap gap-3">
            <h2 className="font-semibold text-gray-800">Структура СПП</h2>
            <DateSelector
              dates={dates}
              value={selectedDate}
              onChange={setSelectedDate}
            />
          </div>

          {treeLoading ? (
            <div className="py-12 text-center text-gray-400 text-sm">Загрузка дерева...</div>
          ) : (
            <SppTree
              nodes={tree}
              checkedIds={checkedIds}
              onCheckedChange={setCheckedIds}
            />
          )}
        </div>

        <DistributionPanel
          checkedIds={checkedIds}
          selectedDate={selectedDate}
          sessionId={sessionId}
          pendingRedisKey={pendingRedisKey}
          onDistribute={handleDistribute}
          onSave={handleSave}
        />
      </div>

      {/* Right column: saved results */}
      <div className="card p-4">
        <SavedList
          items={savedList}
          loading={savedLoading}
          onLoad={handleLoadSnapshot}
        />
      </div>
    </div>
  );
}
