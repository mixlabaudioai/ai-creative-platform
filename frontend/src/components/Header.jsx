import GlassCard from "./GlassCard";

export default function Header() {
  return (
    <GlassCard className="header-card">
      <div>
        <h1>AI Creative Platform</h1>
        <p>Powered by Gemini</p>
      </div>

      <div className="status" aria-label="Connected">
        <span className="status-dot" aria-hidden="true" />
        <span>Connected</span>
      </div>
    </GlassCard>
  );
}
