import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { createDeployment, DeploymentStatus } from "../api/deployments";
import { useDeploymentWs, WsEvent } from "../hooks/useDeploymentWs";

const BASE_DOMAIN = import.meta.env.VITE_BASE_DOMAIN ?? "example.com";

const STATUS_LABEL: Record<string, string> = {
  PENDING: "Pending…",
  QUEUED: "Queued…",
  PULLING: "Pulling image…",
  DEPLOYING: "Starting container…",
  RUNNING: "Running!",
  FAILED: "Failed",
};

function parseEnv(raw: string): Record<string, string> {
  return Object.fromEntries(
    raw
      .split("\n")
      .map((l) => l.trim())
      .filter((l) => l && l.includes("="))
      .map((l) => {
        const idx = l.indexOf("=");
        return [l.slice(0, idx), l.slice(idx + 1)];
      })
  );
}

export default function NewDeploymentPage() {
  const navigate = useNavigate();
  const [slug, setSlug] = useState("");
  const [image, setImage] = useState("");
  const [envRaw, setEnvRaw] = useState("");
  const [memoryLimit, setMemoryLimit] = useState("");
  const [cpuLimit, setCpuLimit] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const [deploymentId, setDeploymentId] = useState<number | null>(null);
  const [liveStatus, setLiveStatus] = useState<DeploymentStatus | null>(null);
  const [liveError, setLiveError] = useState<string | null>(null);

  useDeploymentWs(deploymentId, (evt: WsEvent) => {
    setLiveStatus(evt.status);
    if (evt.error) setLiveError(evt.error);
    if (evt.status === "RUNNING" || evt.status === "FAILED") {
      setTimeout(() => navigate("/"), evt.status === "RUNNING" ? 800 : 2500);
    }
  });

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await createDeployment({
        slug,
        image,
        env_vars: parseEnv(envRaw),
        memory_limit: memoryLimit || undefined,
        cpu_limit: cpuLimit ? parseFloat(cpuLimit) : undefined,
      });
      setDeploymentId(res.id);
      setLiveStatus(res.status);
    } catch (err: any) {
      setError(err.response?.data?.detail ?? "Deployment failed");
      setLoading(false);
    }
  }

  const isTracking = deploymentId !== null;

  return (
    <div style={{ maxWidth: 560 }}>
      <h1 style={{ fontSize: 22, fontWeight: 700, marginBottom: 24 }}>New Deployment</h1>

      {isTracking ? (
        <div className="card" style={{ textAlign: "center", padding: 40 }}>
          <p style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>
            {STATUS_LABEL[liveStatus ?? "PENDING"] ?? liveStatus}
          </p>
          <p style={{ fontSize: 13, color: "#718096" }}>
            {slug}.{BASE_DOMAIN}
          </p>
          {liveError && (
            <p className="error-msg" style={{ marginTop: 12 }}>{liveError}</p>
          )}
          {liveStatus === "FAILED" && (
            <button
              className="btn-ghost"
              style={{ marginTop: 20 }}
              onClick={() => { setDeploymentId(null); setLiveStatus(null); setLiveError(null); setLoading(false); }}
            >
              Try again
            </button>
          )}
        </div>
      ) : (
        <div className="card">
          <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 16 }}>
            <div>
              <label style={{ fontSize: 13, fontWeight: 500 }}>Subdomain slug</label>
              <input
                value={slug}
                onChange={(e) => setSlug(e.target.value)}
                placeholder="my-site"
                pattern="[a-z0-9][a-z0-9\-]{0,61}[a-z0-9]?"
                required
                style={{ marginTop: 4 }}
              />
              <p style={{ fontSize: 12, color: "#718096", marginTop: 3 }}>
                Your site will be at <strong>{slug || "slug"}.{BASE_DOMAIN}</strong>
              </p>
            </div>

            <div>
              <label style={{ fontSize: 13, fontWeight: 500 }}>Docker image</label>
              <input
                value={image}
                onChange={(e) => setImage(e.target.value)}
                placeholder="nginx:latest"
                required
                style={{ marginTop: 4 }}
              />
            </div>

            <div>
              <label style={{ fontSize: 13, fontWeight: 500 }}>Environment variables</label>
              <textarea
                value={envRaw}
                onChange={(e) => setEnvRaw(e.target.value)}
                placeholder={"KEY=value\nANOTHER=foo"}
                rows={4}
                style={{
                  marginTop: 4, width: "100%", padding: "8px 12px",
                  border: "1px solid #cbd5e0", borderRadius: 6,
                  fontFamily: "monospace", fontSize: 13, resize: "vertical",
                }}
              />
            </div>

            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
              <div>
                <label style={{ fontSize: 13, fontWeight: 500 }}>Memory limit</label>
                <input value={memoryLimit} onChange={(e) => setMemoryLimit(e.target.value)} placeholder="512m" style={{ marginTop: 4 }} />
              </div>
              <div>
                <label style={{ fontSize: 13, fontWeight: 500 }}>CPU limit (cores)</label>
                <input type="number" min="0.1" step="0.1" value={cpuLimit} onChange={(e) => setCpuLimit(e.target.value)} placeholder="0.5" style={{ marginTop: 4 }} />
              </div>
            </div>

            {error && <p className="error-msg">{error}</p>}

            <div style={{ display: "flex", gap: 12 }}>
              <button type="submit" className="btn-primary" disabled={loading}>
                {loading ? "Submitting…" : "Deploy"}
              </button>
              <button type="button" className="btn-ghost" onClick={() => navigate("/")}>
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
