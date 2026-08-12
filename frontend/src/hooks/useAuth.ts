import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../lib/api";
import { useAuthStore } from "../store/authStore";
import type { User } from "../types";

interface LoginPayload {
  email: string;
  password: string;
}

interface LoginResponse {
  data: { access_token: string; refresh_token: string; user: User };
}

export function useLogin() {
  const setSession = useAuthStore((s) => s.setSession);
  return useMutation({
    mutationFn: async (payload: LoginPayload) => {
      const res = await api.post<LoginResponse>("/auth/login", payload);
      return res.data.data;
    },
    onSuccess: (data) => {
      setSession(data.user, data.access_token, data.refresh_token);
    },
  });
}

export function useLogout() {
  const logout = useAuthStore((s) => s.logout);
  const queryClient = useQueryClient();
  return () => {
    logout();
    queryClient.clear();
  };
}

export function useMe() {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  const setUser = useAuthStore((s) => s.setUser);
  return useQuery({
    queryKey: ["me"],
    enabled: isAuthenticated,
    queryFn: async () => {
      const res = await api.get<{ data: User }>("/auth/me");
      setUser(res.data.data);
      return res.data.data;
    },
    staleTime: 5 * 60 * 1000,
    retry: false,
  });
}
