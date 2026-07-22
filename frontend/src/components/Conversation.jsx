import { useEffect, useRef } from "react";
import Message from "./Message";

export default function Conversation({ isLoading, messages }) {
  const endOfConversation = useRef(null);

  useEffect(() => {
    endOfConversation.current?.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  }, [isLoading, messages]);

  return (
    <div className="conversation" aria-live="polite">
      {messages.length === 0 && (
        <p className="conversation-empty">Start a conversation to begin.</p>
      )}

      {messages.map((message) => (
        <Message
          key={message.id}
          role={message.role}
          content={message.content}
        />
      ))}
      {isLoading && <p className="conversation-loading">Assistant is thinking…</p>}
      <div ref={endOfConversation} />
    </div>
  );
}
