import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";
import type { Questionnaire } from "../types";

export function useQuestionnaire(projectId: number | undefined) {
  return useQuery({
    queryKey: ["questionnaire", projectId],
    enabled: !!projectId,
    queryFn: async () => {
      const res = await api.get<{ data: Questionnaire }>(`/projects/${projectId}/questionnaire`);
      return res.data.data;
    },
  });
}

export function useSaveQuestionnaire(projectId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (data: Record<string, unknown>) => {
      const res = await api.put<{ data: Questionnaire }>(`/projects/${projectId}/questionnaire`, {
        data,
      });
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["questionnaire", projectId] });
      queryClient.invalidateQueries({ queryKey: ["project", projectId] });
    },
  });
}

export function useCompleteQuestionnaire(projectId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async () => {
      const res = await api.post<{ data: Questionnaire }>(
        `/projects/${projectId}/questionnaire/complete`
      );
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["questionnaire", projectId] });
    },
  });
}
