"use client";
import { Calendar } from "lucide-react";

interface Props {
  dates: string[];
  value: string;
  onChange: (date: string) => void;
}

export function DateSelector({ dates, value, onChange }: Props) {
  return (
    <div className="flex items-center gap-2">
      <Calendar className="w-4 h-4 text-gray-400" />
      <label htmlFor="spp-date" className="text-sm text-gray-600 whitespace-nowrap">
        Срез на дату:
      </label>
      <select
        id="spp-date"
        className="input w-auto min-w-[150px]"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {dates.map((d) => (
          <option key={d} value={d}>
            {new Date(d).toLocaleDateString("ru-RU")}
          </option>
        ))}
      </select>
    </div>
  );
}
