"use client";

import { useEffect, useMemo, useRef, useState } from "react";

type Source = { title: string; chunk_index: number; score: number };
type ChatMessage = { role: "user" | "assistant"; text: string; sources?: Source[] };

type ChatWidgetProps = {
  leadId: string;
  apiUrl: string;
  wsUrl: string;
};

export default function ChatWidget({ leadId, apiUrl, wsUrl }: ChatWidgetProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [text, setText] = useState("");
  const [typing, setTyping] = useState(false);
  const [status, setStatus] = useState<"connecting" | "open" | "closed">("connecting");
  const [loading, setLoading] = useState(false);
  const socketRef = useRef<WebSocket | null>(null);
  const listRef = useRef<HTMLDivElement | null>(null);
  const wsEndpoint = useMemo(() => `${wsUrl.replace(/\/$/, "")}/ws/chat/${leadId}/`, [leadId, wsUrl]);

  useEffect(() => {
    fetch(`${apiUrl.replace(/\/$/, "")}/api/ai/chat/history/${leadId}/`)
      .then((r) => r.json())
      .then((rows) => {
        const initial = rows.map((row: { role: "user" | "assistant"; message: string }) => ({
          role: row.role,
          text: row.message,
        }));
        setMessages(initial);
      })
      .catch(() => null);
  }, [leadId, apiUrl]);

  useEffect(() => {
    const socket = new WebSocket(wsEndpoint);
    socketRef.current = socket;
    socket.onopen = () => setStatus("open");
    socket.onclose = () => setStatus("closed");
    socket.onmessage = (event) => {
      const payload = JSON.parse(event.data);
      if (payload.type === "typing") {
        setTyping(Boolean(payload.is_typing));
      }
      if (payload.type === "message") {
        setMessages((prev) => [
          ...prev,
          { role: "assistant", text: payload.answer, sources: payload.sources || [] },
        ]);
        setLoading(false);
      }
    };
    return () => socket.close();
  }, [wsEndpoint]);

  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight;
    }
  }, [messages, typing]);

  const sendMessage = async () => {
    if (!text.trim()) return;
    const outgoing = text;
    setMessages((prev) => [...prev, { role: "user", text: outgoing }]);
    setText("");
    setLoading(true);
    if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
      socketRef.current.send(JSON.stringify({ message: outgoing }));
      return;
    }
    const response = await fetch(`${apiUrl.replace(/\/$/, "")}/api/ai/chat/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lead_id: leadId, message: outgoing }),
    });
    const payload = await response.json();
    setMessages((prev) => [
      ...prev,
      { role: "assistant", text: payload.answer, sources: payload.sources || [] },
    ]);
    setLoading(false);
  };

  return (
    <div className="w-full max-w-3xl rounded-xl border bg-white p-4 shadow-sm">
      <div className="mb-2 text-sm text-gray-600">WS: {status}</div>
      <div ref={listRef} className="h-96 overflow-y-auto rounded border p-3">
        {messages.map((message, idx) => (
          <div key={idx} className={`mb-3 ${message.role === "user" ? "text-right" : "text-left"}`}>
            <div className={`inline-block rounded px-3 py-2 ${message.role === "user" ? "bg-blue-600 text-white" : "bg-gray-100"}`}>
              {message.text}
            </div>
            {message.sources && message.sources.length > 0 ? (
              <div className="mt-1 text-xs text-gray-500">
                Sources:{" "}
                {message.sources.map((s) => `${s.title}#${s.chunk_index}`).join(", ")}
              </div>
            ) : null}
          </div>
        ))}
        {typing ? <div className="text-sm text-gray-500">Assistant is typing...</div> : null}
        {loading ? <div className="text-sm text-gray-500">Working on your request...</div> : null}
      </div>
      <div className="mt-3 flex gap-2">
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && sendMessage()}
          className="flex-1 rounded border px-3 py-2"
          placeholder="Ask about container prices, delivery, or specs..."
        />
        <button onClick={sendMessage} className="rounded bg-blue-600 px-4 py-2 text-white">
          Send
        </button>
      </div>
    </div>
  );
}
