function SourceChips({
  sources,
}) {
  return (
    <div className="mt-4">

      <div className="text-sm text-slate-400 mb-3">
        Sources
      </div>

      <div className="flex flex-wrap gap-2">

        {sources.map(
          (source, index) => (
            <div
              key={index}
              className="
              bg-blue-950
              text-blue-300
              px-3
              py-2
              rounded-full
              text-sm
              border
              border-blue-800
              "
            >
              📄 {source}
            </div>
          )
        )}

      </div>

    </div>
  );
}

export default SourceChips;