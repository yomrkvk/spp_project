"use client";
import { useState, useCallback } from "react";
import { ChevronRight, ChevronDown, Building2 } from "lucide-react";
import clsx from "clsx";
import type { SppNode } from "@/types";

interface TreeProps {
  nodes: SppNode[];
  checkedIds: Set<number>;
  onCheckedChange: (ids: Set<number>) => void;
}

interface NodeProps {
  node: SppNode;
  checkedIds: Set<number>;
  onCheck: (id: number, checked: boolean) => void;
  defaultOpen?: boolean;
}

function getAllIds(node: SppNode): number[] {
  return [node.id, ...(node.children ?? []).flatMap(getAllIds)];
}

function NodeRow({ node, checkedIds, onCheck, defaultOpen = true }: NodeProps) {
  const [open, setOpen] = useState(defaultOpen);
  const hasChildren = node.children && node.children.length > 0;
  const isChecked = checkedIds.has(node.id);

  const levelStyles = [
    "font-semibold text-gray-800 text-sm",
    "font-medium text-gray-700 text-sm",
    "text-gray-600 text-sm",
  ];

  const bgStyles = [
    "bg-brand-50 hover:bg-brand-100/70",
    "bg-gray-50 hover:bg-gray-100",
    "hover:bg-gray-50",
  ];

  const indent = node.level * 20;

  return (
    <div>
      <div
        className={clsx(
          "flex items-center gap-2 py-2 px-3 rounded-lg cursor-default transition-colors select-none",
          bgStyles[Math.min(node.level, 2)]
        )}
        style={{ marginLeft: indent }}
      >
        {/* Toggle */}
        <button
          type="button"
          className="flex-none text-gray-400 hover:text-gray-600 transition-colors"
          onClick={() => hasChildren && setOpen((v) => !v)}
          aria-label={open ? "Свернуть" : "Развернуть"}
        >
          {hasChildren ? (
            open ? (
              <ChevronDown className="w-4 h-4" />
            ) : (
              <ChevronRight className="w-4 h-4" />
            )
          ) : (
            <span className="w-4 h-4 block" />
          )}
        </button>

        {/* Checkbox */}
        <input
          type="checkbox"
          className="w-4 h-4 rounded accent-brand-600 cursor-pointer flex-none"
          checked={isChecked}
          onChange={(e) => onCheck(node.id, e.target.checked)}
          aria-label={`Выбрать ${node.name}`}
        />

        {/* Node info */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className={clsx(levelStyles[Math.min(node.level, 2)], "truncate")}>
              <span className="text-gray-400 mr-1">{node.code}</span>
              {node.name}
            </span>
            {!node.is_active && (
              <span className="text-xs px-1.5 py-0.5 bg-red-100 text-red-600 rounded">
                Недействующий
              </span>
            )}
          </div>
          {node.departments.length > 0 && (
            <div className="flex items-center gap-1 mt-0.5">
              <Building2 className="w-3 h-3 text-gray-400 flex-none" />
              <span className="text-xs text-gray-400 truncate">
                {node.departments.map((d) => d.name).join(", ")}
              </span>
            </div>
          )}
        </div>

        {/* Amount */}
        {node.amount != null && (
          <span className="text-sm font-mono font-semibold text-brand-700 whitespace-nowrap ml-2">
            {Number(node.amount).toLocaleString("ru-RU", {
              minimumFractionDigits: 2,
              maximumFractionDigits: 2,
            })}{" "}
            <span className="text-xs font-normal text-gray-400">руб.</span>
          </span>
        )}
      </div>

      {/* Children */}
      {hasChildren && open && (
        <div>
          {node.children!.map((child) => (
            <NodeRow
              key={child.id}
              node={child}
              checkedIds={checkedIds}
              onCheck={onCheck}
              defaultOpen={child.level < 2}
            />
          ))}
        </div>
      )}
    </div>
  );
}

export function SppTree({ nodes, checkedIds, onCheckedChange }: TreeProps) {
  const handleCheck = useCallback(
    (id: number, checked: boolean) => {
      const next = new Set(checkedIds);
      if (checked) {
        next.add(id);
      } else {
        next.delete(id);
      }
      onCheckedChange(next);
    },
    [checkedIds, onCheckedChange]
  );

  if (!nodes.length) {
    return (
      <div className="py-10 text-center text-gray-400 text-sm">
        Нет данных для выбранной даты
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-0.5 max-h-[560px] overflow-y-auto pr-1">
      {nodes.map((node) => (
        <NodeRow
          key={node.id}
          node={node}
          checkedIds={checkedIds}
          onCheck={handleCheck}
          defaultOpen
        />
      ))}
    </div>
  );
}
