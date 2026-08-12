import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";
import type { Role, User } from "../types";

export function useUsers(role?: Role) {
  return useQuery({
    queryKey: ["users", role ?? "ALL"],
    queryFn: async () => {
      const res = await api.get<{ data: User[] }>("/users", {
        params: role ? { role } : undefined,
      });
      return res.data.data;
    },
  });
}

interface CreateUserPayload {
  email: string;
  full_name: string;
  password: string;
  role: Role;
}

export function useCreateUser() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (payload: CreateUserPayload) => {
      const res = await api.post<{ data: User }>("/users", payload);
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
    },
  });
}

export function useUpdateUser() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      id,
      ...payload
    }: { id: number; full_name?: string; is_active?: boolean; password?: string }) => {
      const res = await api.patch<{ data: User }>(`/users/${id}`, payload);
      return res.data.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
    },
  });
}
