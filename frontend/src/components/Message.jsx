export default function Message({ role, content }) {
  return <article className={`message message--${role}`}>{content}</article>;
}
