import { useState, FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { createDeployment } from "../api/deployments";

export default function NewDeploymentPage() {
  const navigate = useNavigate();
  const [image, setImage] = useState("");
  const [envRaw, setEnvRaw] = useState("");
  const [memoryLimit, setMemoryLimit] = useState("");
  const [cpuLimit, setCpuLimit] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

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

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await createDeployment({
        image,
        env_vars: parseEnv(envRaw),
        memory_limit: memoryLimit || undefined,
        cpu_limit: cpuLimit ? parseFloat(cpuLimit) : undefined,
      });
      navigate("/");
    } catch (err: any) {
      setError(err.response?.data?.detail ?? "Deployment failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 560 }}>
      <h1 style={{ fontSize: 22, fontWeight: 700, marginBottom: 24 }}>New Deployment</h1>
      <div className="card">
        <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 16 }}>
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
                marginTop: 4,
                width: "100%",
                padding: "8px 12px",
                border: "1px solid #cbd5e0",
                borderRadius: 6,
                fontFamily: "monospace",
                fontSize: 13,
                resize: "vertical",
              }}
            />
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
            <div>
              <label style={{ fontSize: 13, fontWeight: 500 }}>Memory limit</label>
              <input
                value={memoryLimit}
                onChange={(e) => setMemoryLimit(e.target.value)}
                placeholder="512m"
                style={{ marginTop: 4 }}
              />
            </div>
            <div>
              <label style={{ fontSize: 13, fontWeight: 500 }}>CPU limit (cores)</label>
              <input
                type="number"
                min="0.1"
                step="0.1"
                value={cpuLimit}
                onChange={(e) => setCpuLimit(e.target.value)}
                placeholder="0.5"
                style={{ marginTop: 4 }}
              />
            </div>
          </div>

          {error && <p className="error-msg">{error}</p>}

          <div style={{ display: "flex", gap: 12 }}>
            <button type="submit" className="btn-primary" disabled={loading}>
              {loading ? "Deploying…" : "Deploy"}
            </button>
            <button type="button" className="btn-ghost" onClick={() => navigate("/")}>
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
