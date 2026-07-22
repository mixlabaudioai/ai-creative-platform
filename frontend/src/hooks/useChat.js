import { useCallback, useRef, useState } from "react";
import {
  getChatErrorMessage,
  sendChatMessage,
} from "../services/chatService";

function createMessage(id, role, content) {
  return { id, role, content };
}

export default function useChat() {
  const [messages, setMessages] = useState([]);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState(null);
  const nextMessageId = useRef(1);
  const lastPrompt = useRef("");

  const getNextMessageId = () => {
    const id = `message-${nextMessageId.current}`;
    nextMessageId.current += 1;
    return id;
  };

  const requestAssistantResponse = useCallback(async (prompt) => {
    setIsSending(true);
    setError(null);

    try {
      const response = await sendChatMessage(prompt);

      setMessages((currentMessages) => [
        ...currentMessages,
        createMessage(getNextMessageId(), "assistant", response),
      ]);
    } catch (requestError) {
      setError({
        message: getChatErrorMessage(requestError),
        prompt,
      });
    } finally {
      setIsSending(false);
    }
  }, []);

  const sendMessage = useCallback(
    (content) => {
      const prompt = content.trim();
      if (!prompt || isSending) return;

      lastPrompt.current = prompt;
      setMessages((currentMessages) => [
        ...currentMessages,
        createMessage(getNextMessageId(), "user", prompt),
      ]);

      void requestAssistantResponse(prompt);
    },
    [isSending, requestAssistantResponse],
  );

  const retryLastMessage = useCallback(() => {
    if (!lastPrompt.current || isSending) return;

    void requestAssistantResponse(lastPrompt.current);
  }, [isSending, requestAssistantResponse]);

  return {
    messages,
    isSending,
    error,
    sendMessage,
    retryLastMessage,
  };
}
