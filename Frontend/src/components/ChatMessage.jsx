import SourceChips from "./SourceChips";

function ChatMessage({
  role,
  content,
  sources,
}) {

  const isUser = role === "user";

  const copyAnswer = () => {
    navigator.clipboard.writeText(content);
  };

  return (
    <div
      className={`flex ${
        isUser ? "justify-end" : "justify-start"
      }`}
    >

      <div
        className={`
          max-w-[850px]
          w-fit
          rounded-3xl
          px-5
          py-4
          shadow-xl
          ${
            isUser
              ? "bg-blue-600 text-white"
              : "bg-slate-800 text-slate-100"
          }
        `}
      >

        <div className="font-semibold mb-3">
          {isUser
            ? "👤 You"
            : "🤖 Assistant"}
        </div>

        <div className="leading-8 whitespace-pre-wrap break-words">
          {content.replace(
            /(\d+\.)/g,
            "\n$1"
          )}
        </div>

        {!isUser && (
          <button
            onClick={copyAnswer}
            className="
            mt-4
            bg-slate-700
            hover:bg-slate-600
            px-4
            py-2
            rounded-xl
            transition
            "
          >
            📋 Copy Answer
          </button>
        )}

        {!isUser &&
          sources?.length > 0 && (
            <SourceChips
              sources={sources}
            />
          )}

      </div>

    </div>
  );
}

export default ChatMessage;