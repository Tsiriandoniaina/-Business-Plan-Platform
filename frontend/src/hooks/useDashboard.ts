import { useQuery } from "@tanstack/react-query";
import { api } from "../lib/api";
import type { DashboardStats, Project } from "../types";

export function useDashboardStats() {
  return useQuery({
    queryKey: ["dashboard-stats"],
    queryFn: async () => {
      const res = await api.get<{ data: DashboardStats }>("/dashboard/stats");
      return res.data.data;
    },
  });
}

export function useDashboardQueue() {
  return useQuery({
    queryKey: ["dashboard-queue"],
    queryFn: async () => {
      const res = await api.get<{ data: Project[] }>("/dashboard/queue");
      return res.data.data;
    },
  });
}
