import type {
  SppNode,
  DistributeRequest,
  DistributeResponse,
  CalculationResult,
} from "@/types";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}/api/v1${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`${res.status}: ${text}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  getDates(): Promise<{ dates: string[] }> {
    return request("/spp/dates");
  },

  getTree(atDate: string): Promise<{ date: string; nodes: SppNode[] }> {
    return request(`/spp/tree?at_date=${atDate}`);
  },

  distribute(body: DistributeRequest): Promise<DistributeResponse> {
    return request("/distribution/run", {
      method: "POST",
      body: JSON.stringify(body),
    });
  },

  saveCalculation(
    redisKey: string,
    sessionId: string
  ): Promise<CalculationResult> {
    return request("/distribution/save", {
      method: "POST",
      body: JSON.stringify({ redis_key: redisKey, session_id: sessionId }),
    });
  },

  listCalculations(sessionId: string): Promise<{ items: CalculationResult[] }> {
    return request(`/calculations?session_id=${sessionId}`);
  },

  getCalculation(id: string): Promise<CalculationResult> {
    return request(`/calculations/${id}`);
  },

  exportUrl(id: string): string {
    return `${BASE}/api/v1/calculations/${id}/export`;
  },
};
