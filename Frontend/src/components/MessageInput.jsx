import { useState } from "react";

function MessageInput({ sendMessage }) {

  const [question, setQuestion] =
    useState("");

  const handleSend = () => {

    if (!question.trim()) return;

    sendMessage(question);

    setQuestion("");
  };

  const handleKeyDown = (e) => {

    if (
      e.key === "Enter" &&
      !e.shiftKey
    ) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="border-t border-slate-800 bg-slate-900">

      <div className="max-w-5xl mx-auto p-5">

        <div className="flex gap-3">

          <textarea
            value={question}
            rows={2}
            placeholder="Ask a question..."
            onChange={(e) =>
              setQuestion(
                e.target.value
              )
            }
            onKeyDown={
              handleKeyDown
            }
            className="
              flex-1
              bg-slate-800
              text-white
              rounded-2xl
              px-4
              py-3
              outline-none
              resize-none
              border
              border-slate-700
            "
          />

          <button
            onClick={handleSend}
            className="
              bg-blue-600
              hover:bg-blue-700
              px-6
              rounded-2xl
              text-xl
              transition
            "
          >
            ➤
          </button>

        </div>

      </div>

    </div>
  );
}

export default MessageInput;