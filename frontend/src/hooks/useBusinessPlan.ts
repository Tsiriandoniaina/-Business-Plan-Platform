import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";
import type { BPSectionKey, BusinessPlan } from "../types";

export function useBusinessPlan(projectId: number | undefined) {
  return useQuery({
    queryKey: ["business-plan", projectId],
    enabled: !!projectId,
    queryFn: async () => {
      const res = await api.get<{ data: BusinessPlan | null }>(
        `/projects/${projectId}/business-plan`
      );
      return res.data.data;
    },
  });
}

export function useGenerateBusinessPlan(projectId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async () => {
      const res = await api.post<{ data: BusinessPlan }>(
        `/projects/${projectId}/business-plan/generate`
      );
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["business-plan", projectId] });
    },
  });
}

export function useRegenerateSection(projectId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (section: BPSectionKey) => {
      const res = await api.post<{ data: BusinessPlan }>(
        `/projects/${projectId}/business-plan/regenerate-section`,
        { section }
      );
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["business-plan", projectId] });
    },
  });
}

export function useUpdateSection(projectId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ section, content }: { section: BPSectionKey; content: string }) => {
      const res = await api.patch<{ data: BusinessPlan }>(
        `/projects/${projectId}/business-plan/sections/${section}`,
        { content }
      );
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["business-plan", projectId] });
    },
  });
}
