import { useState } from "react";
import axios from "axios";

import ChatMessage from "./ChatMessage";
import MessageInput from "./MessageInput";

function ChatContainer() {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const sendMessage = async (question) => {
    if (!question.trim()) return;

    setMessages((prev) => [
      ...prev,
      {
        role: "user",
        content: question,
      },
    ]);

    setLoading(true);

    try {
      const response = await axios.post(
        "http://127.0.0.1:8000/ask",
        {
          question,
        }
      );

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: response.data.answer,
          sources: response.data.sources,
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Unable to connect to backend.",
          sources: [],
        },
      ]);
    }

    setLoading(false);
  };

  return (
    <div className="h-screen bg-slate-950 text-white flex flex-col">
      
      <div className="border-b border-slate-800 py-5">
        <h1 className="text-center text-4xl font-bold text-blue-400">
          🤖 Industrial Knowledge Assistant
        </h1>
      </div>

      <div className="flex-1 overflow-y-auto">
        <div className="max-w-5xl mx-auto px-6 py-6">

          {messages.length === 0 && (
            <div className="text-center text-slate-400 mt-24">
              Ask a question from your knowledge base
            </div>
          )}

          <div className="space-y-6">
            {messages.map((msg, idx) => (
              <ChatMessage
                key={idx}
                role={msg.role}
                content={msg.content}
                sources={msg.sources}
              />
            ))}
          </div>

          {loading && (
            <div className="mt-6">
              <div className="bg-slate-800 inline-block px-4 py-3 rounded-2xl">
                🤖 Thinking...
              </div>
            </div>
          )}

        </div>
      </div>

      <MessageInput sendMessage={sendMessage} />
    </div>
  );
}

export default ChatContainer;