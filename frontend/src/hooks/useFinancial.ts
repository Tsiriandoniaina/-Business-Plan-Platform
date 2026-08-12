import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";
import type { FinancialData } from "../types";

export function useFinancial(projectId: number | undefined) {
  return useQuery({
    queryKey: ["financial", projectId],
    enabled: !!projectId,
    queryFn: async () => {
      const res = await api.get<{ data: FinancialData }>(`/projects/${projectId}/financial`);
      return res.data.data;
    },
  });
}

export function useRunFinancial(projectId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async () => {
      const res = await api.post<{ data: FinancialData }>(`/projects/${projectId}/financial/run`);
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["financial", projectId] });
      queryClient.invalidateQueries({ queryKey: ["project", projectId] });
    },
  });
}
