export interface Department {
  id: number;
  code: string;
  name: string;
}

export interface SppNode {
  id: number;
  business_key: string;
  parent_business_key: string | null;
  code: string;
  name: string;
  level: number;
  is_active: boolean;
  valid_from: string;
  valid_to: string | null;
  departments: Department[];
  children: SppNode[];
  amount: string | null;
}

export interface DistributeRequest {
  selected_ids: number[];
  total_amount: number;
  spp_date: string;
  session_id: string;
}

export interface DistributeResponse {
  redis_key: string;
  nodes: SppNode[];
  total_amount: string;
}

export interface CalculationResult {
  id: string;
  session_id: string;
  total_amount: string;
  spp_valid_date: string;
  status: string;
  created_at: string;
  snapshot: {
    nodes: SppNode[];
    total_amount: string;
    spp_date: string;
    session_id: string;
  };
}

export type WsEvent =
  | { event: "calculation_saved" } & Omit<CalculationResult, "snapshot"> & { snapshot: CalculationResult["snapshot"] };
