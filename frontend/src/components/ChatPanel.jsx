import Conversation from "./Conversation";
import ChatInput from "./ChatInput";
import useChat from "../hooks/useChat";

export default function ChatPanel() {
  const { messages, isSending, error, sendMessage, retryLastMessage } = useChat();

  return (
    <section
      className="chat-panel"
      aria-busy={isSending}
      aria-label="Conversation"
    >
      <Conversation isLoading={isSending} messages={messages} />

      {error && (
        <div className="chat-error" role="alert">
          <span>{error.message}</span>
          <button onClick={retryLastMessage} type="button">
            Retry
          </button>
        </div>
      )}

      <ChatInput disabled={isSending} onSend={sendMessage} />
    </section>
  );
}
