import api, { apiUrl } from "./api";

const chatEndpoint = "/chat";

export async function sendChatMessage(message) {
  if (!apiUrl) {
    throw new Error("Chat is not configured. Set VITE_API_URL and try again.");
  }

  const { data } = await api.post(chatEndpoint, { message });

  if (!data?.success || typeof data.response !== "string") {
    throw new Error(data?.error || "The chat service returned an invalid response.");
  }

  return data.response;
}

export function getChatErrorMessage(error) {
  const serverMessage = error.response?.data?.error;

  if (typeof serverMessage === "string" && serverMessage.trim()) {
    return serverMessage;
  }

  if (error.code === "ECONNABORTED") {
    return "The chat service took too long to respond. Please try again.";
  }

  if (error.message) {
    return error.message;
  }

  return "Unable to reach the chat service. Please try again.";
}
