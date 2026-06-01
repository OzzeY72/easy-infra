import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { generateSite } from "../api/ai";
import { DeploymentStatus } from "../api/deployments";
import { getSite, publishSite, saveSite, SiteDetail } from "../api/sites";
import GrapesEditor, { GrapesEditorHandle } from "../components/GrapesEditor";
import { useDeploymentWs, WsEvent } from "../hooks/useDeploymentWs";

const BASE_DOMAIN = import.meta.env.VITE_BASE_DOMAIN ?? "example.com";

const PUBLISH_STATUS_LABEL: Record<string, string> = {
  PENDING: "Pending…",
  QUEUED: "Queued…",
  BUILDING: "Building image…",
  DEPLOYING: "Starting container…",
  RUNNING: "Live!",
  FAILED: "Build failed",
};

export default function BuilderPage() {
  const { id } = useParams<{ id: string }>();
  const siteId = Number(id);
  const navigate = useNavigate();

  const editorRef = useRef<GrapesEditorHandle>(null);

  const [site, setSite] = useState<SiteDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState("");

  // ── publish tracking ──────────────────────────────────────────────────────
  const [deploymentId, setDeploymentId] = useState<number | null>(null);
  const [publishStatus, setPublishStatus] = useState<DeploymentStatus | null>(null);
  const [publishError, setPublishError] = useState<string | null>(null);

  const isPublishing =
    deploymentId !== null &&
    publishStatus !== null &&
    publishStatus !== "RUNNING" &&
    publishStatus !== "FAILED";

  useDeploymentWs(deploymentId, (evt: WsEvent) => {
    setPublishStatus(evt.status);
    if (evt.error) setPublishError(evt.error);
  });

  const [aiOpen, setAiOpen] = useState(false);
  const [aiPrompt, setAiPrompt] = useState("");
  const [aiLoading, setAiLoading] = useState(false);
  const [aiError, setAiError] = useState("");

  const load = useCallback(async () => {
    try {
      const s = await getSite(siteId);
      setSite(s);
    } catch {
      setError("Failed to load site");
    } finally {
      setLoading(false);
    }
  }, [siteId]);

  useEffect(() => { load(); }, [load]);

  async function handleSave() {
    if (!editorRef.current) return;
    setSaving(true);
    setSaved(false);
    try {
      await saveSite(siteId, {
        grapes_data: editorRef.current.getProjectData(),
        html: editorRef.current.getHtml(),
        css: editorRef.current.getCss(),
      });
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch {
      setError("Failed to save");
    } finally {
      setSaving(false);
    }
  }

  async function handlePublish() {
    if (!editorRef.current) return;
    setSaving(true);
    try {
      await saveSite(siteId, {
        grapes_data: editorRef.current.getProjectData(),
        html: editorRef.current.getHtml(),
        css: editorRef.current.getCss(),
      });
    } finally {
      setSaving(false);
    }

    setPublishError(null);
    setPublishStatus("PENDING");
    try {
      const res = await publishSite(siteId);
      setDeploymentId(res.id);
      setPublishStatus(res.status);
    } catch (err: any) {
      setPublishError(err.response?.data?.detail ?? "Publish failed");
      setPublishStatus("FAILED");
    }
  }

  async function handleGenerate() {
    if (!aiPrompt.trim() || !editorRef.current) return;
    setAiError("");
    setAiLoading(true);
    try {
      const { html, css } = await generateSite(aiPrompt);
      editorRef.current.setContent(html, css);
      setAiOpen(false);
      setAiPrompt("");
    } catch (err: any) {
      setAiError(err.response?.data?.detail ?? "Generation failed");
    } finally {
      setAiLoading(false);
    }
  }

  if (loading) {
    return <div style={{ padding: 32, color: "#718096" }}>Loading editor…</div>;
  }
  if (error || !site) {
    return (
      <div style={{ padding: 32 }}>
        <p className="error-msg">{error || "Site not found"}</p>
      </div>
    );
  }

  const liveUrl = `https://${site.slug}.${BASE_DOMAIN}`;

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100vh" }}>

      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 12,
          padding: "8px 16px",
          background: "#2d3748",
          color: "#fff",
          flexShrink: 0,
        }}
      >
        <button
          onClick={() => navigate("/sites")}
          className="btn-ghost"
          style={{ color: "#a0aec0", borderColor: "#4a5568", fontSize: 13 }}
        >
          ← Sites
        </button>

        <span style={{ fontWeight: 600, fontSize: 15 }}>{site.name}</span>
        <code style={{ fontSize: 12, color: "#90cdf4" }}>
          {site.slug}.{BASE_DOMAIN}
        </code>

        <div style={{ marginLeft: "auto", display: "flex", gap: 10, alignItems: "center" }}>
          <button
            onClick={() => { setAiOpen((v) => !v); setAiError(""); }}
            style={{
              background: aiOpen ? "#6b46c1" : "#553c9a",
              color: "#fff",
              border: "none",
              borderRadius: 6,
              padding: "5px 12px",
              fontSize: 13,
              cursor: "pointer",
            }}
          >
            ✨ AI Generate
          </button>

          {saved && <span style={{ color: "#68d391", fontSize: 13 }}>Saved ✓</span>}

          <button
            onClick={handleSave}
            className="btn-ghost"
            disabled={saving}
            style={{ color: "#e2e8f0", borderColor: "#4a5568", fontSize: 13 }}
          >
            {saving ? "Saving…" : "Save"}
          </button>

          {publishStatus && publishStatus !== "RUNNING" && (
            <span
              style={{
                fontSize: 13,
                color: publishStatus === "FAILED" ? "#fc8181" : "#fbd38d",
              }}
            >
              {PUBLISH_STATUS_LABEL[publishStatus] ?? publishStatus}
              {publishError && `: ${publishError}`}
            </span>
          )}

          {publishStatus === "RUNNING" && (
            <a
              href={liveUrl}
              target="_blank"
              rel="noreferrer"
              style={{ color: "#68d391", fontSize: 13 }}
            >
              🟢 Live → {site.slug}.{BASE_DOMAIN}
            </a>
          )}

          <button
            onClick={handlePublish}
            className="btn-primary"
            disabled={saving || isPublishing}
            style={{ fontSize: 13 }}
          >
            {isPublishing
              ? "Publishing…"
              : site.is_published
              ? "Republish"
              : "Publish Website"}
          </button>
        </div>
      </div>

      {aiOpen && (
        <div
          style={{
            background: "#1a202c",
            borderBottom: "1px solid #4a5568",
            padding: "14px 20px",
            display: "flex",
            flexDirection: "column",
            gap: 10,
            flexShrink: 0,
          }}
        >
          <p style={{ color: "#e2e8f0", fontSize: 13, fontWeight: 600, margin: 0 }}>
            Describe your website and AI will generate it for you
          </p>
          <div style={{ display: "flex", gap: 10 }}>
            <textarea
              value={aiPrompt}
              onChange={(e) => setAiPrompt(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) handleGenerate();
              }}
              placeholder="e.g. A modern landing page for a coffee shop"
              rows={3}
              style={{
                flex: 1,
                padding: "8px 12px",
                background: "#2d3748",
                border: "1px solid #4a5568",
                borderRadius: 6,
                color: "#e2e8f0",
                fontSize: 13,
                fontFamily: "inherit",
                resize: "vertical",
                outline: "none",
              }}
            />
            <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
              <button
                onClick={handleGenerate}
                disabled={aiLoading || !aiPrompt.trim()}
                style={{
                  background: aiLoading ? "#553c9a" : "#6b46c1",
                  color: "#fff",
                  border: "none",
                  borderRadius: 6,
                  padding: "8px 20px",
                  fontSize: 13,
                  fontWeight: 600,
                  cursor: aiLoading ? "not-allowed" : "pointer",
                  opacity: aiLoading || !aiPrompt.trim() ? 0.7 : 1,
                  whiteSpace: "nowrap",
                }}
              >
                {aiLoading ? "Generating…" : "Generate ↵"}
              </button>
              <p style={{ color: "#718096", fontSize: 11, margin: 0, textAlign: "center" }}>
                Ctrl+Enter
              </p>
            </div>
          </div>
          {aiError && <p className="error-msg">{aiError}</p>}
          {aiLoading && (
            <p style={{ color: "#a0aec0", fontSize: 12, margin: 0 }}>
              Talking to OpenAI… this usually takes 5–15 seconds ⏳
            </p>
          )}
        </div>
      )}

      <div style={{ flex: 1, overflow: "hidden" }}>
        <GrapesEditor ref={editorRef} initialData={site.grapes_data} />
      </div>
    </div>
  );
}
