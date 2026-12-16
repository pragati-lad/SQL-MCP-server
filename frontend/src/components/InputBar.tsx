import { useState } from "react";

interface InputBarProps {
  onSend: (message: string) => void;
  onChart: () => void;
  disabled: boolean;
  chartEnabled: boolean;
}

export default function InputBar({
  onSend,
  onChart,
  disabled,
  chartEnabled,
}: InputBarProps) {
  const [text, setText] = useState("");

  const handleSubmit = () => {
    const trimmed = text.trim();
    if (!trimmed) return;
    onSend(trimmed);
    setText("");
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="input-bar">
      <input
        type="text"
        className="input-field"
        placeholder="Ask about Spotify data..."
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        disabled={disabled}
      />
      <button
        className="chart-btn"
        onClick={onChart}
        disabled={disabled || !chartEnabled}
        title="Generate chart from last query"
      >
        &#9783;
      </button>
      <button
        className="send-btn"
        onClick={handleSubmit}
        disabled={disabled || !text.trim()}
      >
        Send
      </button>
    </div>
  );
}
