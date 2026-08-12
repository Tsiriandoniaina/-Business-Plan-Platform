import { useState } from "react";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import { useLogin } from "../hooks/useAuth";
import { useAuthStore } from "../store/authStore";
import { Button } from "../components/ui/Button";
import { Input, Label, FieldError } from "../components/ui/Field";
import { extractApiErrorMessage } from "../lib/api";

const schema = z.object({
  email: z.string().min(1, "L'email est requis").email("Email invalide"),
  password: z.string().min(1, "Le mot de passe est requis"),
});

type FormValues = z.infer<typeof schema>;

export function LoginPage() {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  const navigate = useNavigate();
  const location = useLocation();
  const login = useLogin();
  const [showPassword, setShowPassword] = useState(false);

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  if (isAuthenticated) {
    const redirectTo = (location.state as { from?: Location })?.from?.pathname || "/";
    return <Navigate to={redirectTo} replace />;
  }

  const fillDemo = (email: string, password: string) => {
    setValue("email", email, { shouldValidate: true });
    setValue("password", password, { shouldValidate: true });
  };

  const onSubmit = (values: FormValues) => {
    login.mutate(values, {
      onSuccess: () => {
        toast.success("Connexion réussie");
        navigate("/", { replace: true });
      },
      onError: (err) => {
        const raw = extractApiErrorMessage(err, "Invalid credentials");
        const translated =
          raw.toLowerCase().includes("invalid credentials")
            ? "Identifiants invalides. Vérifiez l'email et le mot de passe."
            : raw.toLowerCase().includes("account is disabled")
            ? "Ce compte est désactivé."
            : raw.toLowerCase().includes("email and password are required")
            ? "Email et mot de passe requis."
            : raw;
        toast.error(translated);
      },
    });
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-50 px-4">
      <div className="w-full max-w-sm">
        <div className="mb-8 text-center">
          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-primary-700 text-lg font-bold text-white">
            A
          </div>
          <h1 className="text-xl font-semibold text-slate-900">ALTIORA Business Plan</h1>
          <p className="mt-1 text-sm text-slate-500">Connectez-vous à votre espace</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <div>
            <Label htmlFor="email" required>
              Email
            </Label>
            <Input id="email" type="email" placeholder="vous@exemple.com" {...register("email")} />
            <FieldError>{errors.email?.message}</FieldError>
          </div>
          <div>
            <Label htmlFor="password" required>
              Mot de passe
            </Label>
            <div className="relative">
              <Input
                id="password"
                type={showPassword ? "text" : "password"}
                placeholder="••••••••"
                className="pr-10"
                {...register("password")}
              />
              <button
                type="button"
                onClick={() => setShowPassword((v) => !v)}
                aria-label={showPassword ? "Masquer le mot de passe" : "Afficher le mot de passe"}
                aria-pressed={showPassword}
                className="absolute inset-y-0 right-0 flex w-10 items-center justify-center text-slate-400 hover:text-slate-600 focus:outline-none focus:text-slate-600"
              >
                {showPassword ? (
                  <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94" />
                    <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19" />
                    <path d="M14.12 14.12a3 3 0 1 1-4.24-4.24" />
                    <line x1="1" y1="1" x2="23" y2="23" />
                  </svg>
                ) : (
                  <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
                    <circle cx="12" cy="12" r="3" />
                  </svg>
                )}
              </button>
            </div>
            <FieldError>{errors.password?.message}</FieldError>
          </div>
          <Button type="submit" className="w-full" loading={login.isPending}>
            Se connecter
          </Button>
        </form>

        <div className="mt-6 rounded-lg border border-slate-200 bg-white p-4 text-xs text-slate-500">
          <p className="mb-1 font-medium text-slate-700">Comptes de démonstration (cliquer pour pré-remplir)</p>
          <button type="button" onClick={() => fillDemo("direction@altiora.local", "Direction123!")} className="block w-full text-left hover:text-slate-700">
            Direction : direction@altiora.local / Direction123!
          </button>
          <button type="button" onClick={() => fillDemo("consultant@altiora.local", "Consultant123!")} className="block w-full text-left hover:text-slate-700">
            Consultant : consultant@altiora.local / Consultant123!
          </button>
          <button type="button" onClick={() => fillDemo("client@example.local", "Client123!")} className="block w-full text-left hover:text-slate-700">
            Client : client@example.local / Client123!
          </button>
        </div>
      </div>
    </div>
  );
}
