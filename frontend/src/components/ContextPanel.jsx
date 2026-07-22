export default function ContextPanel() {
  return (
    <aside className="context-panel" aria-label="Workspace context">
      <section className="context-card">
        <p className="context-card__eyebrow">Workspace</p>
        <h2>Creative assistant</h2>
        <p>
          Your local workspace is ready. Chat responses remain local to the
          interface until the chat service is connected in a later phase.
        </p>
      </section>

      <section className="context-card">
        <p className="context-card__eyebrow">Available areas</p>
        <ul className="context-list">
          <li>Blender workflows</li>
          <li>Finance tools</li>
          <li>Meta Ads insights</li>
        </ul>
      </section>
    </aside>
  );
}
