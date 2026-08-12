import { useExportProject } from "../../hooks/useExport";
import { Card, CardBody, CardHeader } from "../ui/Card";
import { Button } from "../ui/Button";
import { ErrorBanner } from "../ui/Feedback";
import type { Project } from "../../types";

const FORMATS: { key: "docx" | "pdf" | "xlsx"; label: string; description: string }[] = [
  { key: "docx", label: "Word (.docx)", description: "Document complet du business plan, prêt à personnaliser." },
  { key: "pdf", label: "PDF (.pdf)", description: "Version finale à partager avec les parties prenantes." },
  { key: "xlsx", label: "Excel (.xlsx)", description: "Tableaux financiers détaillés pour analyse." },
];

export function ExportTab({ project }: { project: Project }) {
  const { download, loadingFormat, error } = useExportProject(project.id);
  const isClientBlocked = false; // le backend refuse déjà l'export client si non approuvé

  return (
    <div className="space-y-4">
      {project.status !== "APPROVED" && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-2 text-sm text-amber-700">
          Ce dossier n'est pas encore approuvé par la direction. L'export reste disponible aux consultants et à la
          direction ; le client ne pourra exporter qu'après approbation.
        </div>
      )}
      {error && <ErrorBanner message={error} />}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        {FORMATS.map((f) => (
          <Card key={f.key}>
            <CardHeader title={f.label} />
            <CardBody className="space-y-3">
              <p className="text-sm text-slate-500">{f.description}</p>
              <Button
                className="w-full"
                variant="outline"
                disabled={isClientBlocked}
                loading={loadingFormat === f.key}
                onClick={() => download(f.key)}
              >
                Télécharger
              </Button>
            </CardBody>
          </Card>
        ))}
      </div>
    </div>
  );
}
