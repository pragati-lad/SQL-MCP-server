import { useCallback, useState } from "react";
import { generateChart, resetConversation, sendMessage } from "./api";
import ChatWindow from "./components/ChatWindow";
import Header from "./components/Header";
import InputBar from "./components/InputBar";
import type { Message } from "./types";

let nextId = 0;
function makeId() {
  return String(++nextId);
}

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [hasChartData, setHasChartData] = useState(false);

  const addMessage = useCallback(
    (role: Message["role"], content: string, chartBase64?: string) => {
      setMessages((prev) => [
        ...prev,
        { id: makeId(), role, content, chartBase64 },
      ]);
    },
    []
  );

  const handleSend = useCallback(
    async (text: string) => {
      addMessage("user", text);
      setLoading(true);
      try {
        const res = await sendMessage(text);
        addMessage("assistant", res.reply);
        setHasChartData(res.has_chart_data);
      } catch (err: unknown) {
        const msg = err instanceof Error ? err.message : "Something went wrong";
        addMessage("error", msg);
      } finally {
        setLoading(false);
      }
    },
    [addMessage]
  );

  const handleChart = useCallback(async () => {
    setLoading(true);
    try {
      const res = await generateChart();
      addMessage("assistant", "Here's your chart:", res.image_base64);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Chart generation failed";
      addMessage("error", msg);
    } finally {
      setLoading(false);
    }
  }, [addMessage]);

  const handleReset = useCallback(async () => {
    try {
      await resetConversation();
      setMessages([]);
      setHasChartData(false);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Reset failed";
      addMessage("error", msg);
    }
  }, [addMessage]);

  return (
    <div className="app">
      <Header onReset={handleReset} disabled={loading} />
      <ChatWindow messages={messages} loading={loading} />
      <InputBar
        onSend={handleSend}
        onChart={handleChart}
        disabled={loading}
        chartEnabled={hasChartData}
      />
    </div>
  );
}
