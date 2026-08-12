import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";
import type { Project, Validation, ValidationDecision } from "../types";

export function useValidations(projectId: number | undefined) {
  return useQuery({
    queryKey: ["validations", projectId],
    enabled: !!projectId,
    queryFn: async () => {
      const res = await api.get<{ data: Validation[] }>(`/projects/${projectId}/validations`);
      return res.data.data;
    },
  });
}

export function useValidateProject(projectId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ decision, comments }: { decision: ValidationDecision; comments?: string }) => {
      const res = await api.post<{ data: { validation: Validation; project: Project } }>(
        `/projects/${projectId}/validate`,
        { decision, comments }
      );
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["validations", projectId] });
      queryClient.invalidateQueries({ queryKey: ["project", projectId] });
      queryClient.invalidateQueries({ queryKey: ["projects"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-queue"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-stats"] });
    },
  });
}
