import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";
import type { Hypothesis } from "../types";

export function useHypotheses(projectId: number | undefined) {
  return useQuery({
    queryKey: ["hypotheses", projectId],
    enabled: !!projectId,
    queryFn: async () => {
      const res = await api.get<{ data: Hypothesis }>(`/projects/${projectId}/hypotheses`);
      return res.data.data;
    },
  });
}

export function useSaveHypotheses(projectId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: Partial<Hypothesis>) => {
      const res = await api.put<{ data: Hypothesis }>(`/projects/${projectId}/hypotheses`, payload);
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["hypotheses", projectId] });
    },
  });
}
