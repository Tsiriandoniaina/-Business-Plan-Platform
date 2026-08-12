import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";
import type { Project } from "../types";

export function useProjects(status?: string) {
  return useQuery({
    queryKey: ["projects", status ?? "ALL"],
    queryFn: async () => {
      const res = await api.get<{ data: Project[] }>("/projects", {
        params: status ? { status } : undefined,
      });
      return res.data.data;
    },
  });
}

export function useProject(projectId: number | undefined) {
  return useQuery({
    queryKey: ["project", projectId],
    enabled: !!projectId,
    queryFn: async () => {
      const res = await api.get<{ data: Project }>(`/projects/${projectId}`);
      return res.data.data;
    },
  });
}

interface CreateProjectPayload {
  name: string;
  sector?: string;
  description?: string;
  client_email?: string;
  client_name?: string;
  client_id?: number;
}

export function useCreateProject() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: CreateProjectPayload) => {
      const res = await api.post<{ data: Project }>("/projects", payload);
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });
}

export function useUpdateProject(projectId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: Partial<Pick<Project, "name" | "sector" | "description">>) => {
      const res = await api.patch<{ data: Project }>(`/projects/${projectId}`, payload);
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["project", projectId] });
      queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });
}

export function useSubmitProject(projectId: number) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async () => {
      const res = await api.post<{ data: Project }>(`/projects/${projectId}/submit`);
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["project", projectId] });
      queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });
}
