import { useState } from "react";
import { api } from "../lib/api";

export type ExportFormat = "docx" | "pdf" | "xlsx";

export function useExportProject(projectId: number) {
  const [loadingFormat, setLoadingFormat] = useState<ExportFormat | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function download(format: ExportFormat) {
    setLoadingFormat(format);
    setError(null);
    try {
      const res = await api.get(`/projects/${projectId}/export`, {
        params: { format },
        responseType: "blob",
      });
      const disposition = res.headers["content-disposition"] as string | undefined;
      const match = disposition?.match(/filename=([^;]+)/);
      const filename = match?.[1]?.trim() || `business_plan.${format}`;
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch {
      setError("Le téléchargement a échoué. Vérifiez que le dossier peut être exporté.");
    } finally {
      setLoadingFormat(null);
    }
  }

  return { download, loadingFormat, error };
}
