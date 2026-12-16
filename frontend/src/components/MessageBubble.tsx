import type { Message } from "../types";

interface MessageBubbleProps {
  message: Message;
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  return (
    <div className={`bubble-row ${message.role}`}>
      <div className={`bubble ${message.role}`}>
        <div className="bubble-content">{message.content}</div>
        {message.chartBase64 && (
          <img
            className="chart-image"
            src={`data:image/png;base64,${message.chartBase64}`}
            alt="SpotifyQL Chart"
          />
        )}
      </div>
    </div>
  );
}
