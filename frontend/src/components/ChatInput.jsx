import { useState } from "react";

export default function ChatInput({ disabled, onSend }) {
  const [text, setText] = useState("");

  function submit(event) {
    event.preventDefault();

    const message = text.trim();
    if (!message) return;

    onSend(message);
    setText("");
  }

  return (
    <form className="chat-input" onSubmit={submit}>
      <label className="sr-only" htmlFor="chat-message">
        Message
      </label>
      <input
        id="chat-message"
        type="text"
        value={text}
        onChange={(event) => setText(event.target.value)}
        disabled={disabled}
        placeholder="Ask anything..."
      />
      <button disabled={disabled} type="submit">
        {disabled ? "Sending..." : "Send"}
      </button>
    </form>
  );
}
